"""Build an immutable, one-project SQLite search index from explicit local inputs."""
from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile

from marm import validate

LIMIT = 100000
SCHEMA = "starlotus.knowledge.v1"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def document_chunks(text, suffix):
    """Offsets in the decoded source. Prefer whole sections and top-level definitions."""
    start = 0
    fence = None
    for match in re.finditer(r"(?m)^.+$", text):
        line = match[0]
        if suffix == ".md":
            marker = re.match(r" {0,3}(`{3,}|~{3,})", line)
            if fence:
                if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                    fence = None
                continue
            if marker:
                fence = marker[1]
            boundary = re.match(r" {0,3}#{1,6}\s", line)
        else:
            boundary = re.match(r"(?:async )?(?:def|class|function|fn|func)\s", line)
        if boundary and match.start() > start:
            yield from split_passage(text, start, match.start())
            start = match.start()
    yield from split_passage(text, start, len(text))


def split_passage(text, start, end):
    """Keep normal blocks intact. Only split a token if it exceeds the maximum."""
    while start < end:
        if end - start <= 2000:
            stop = end
        else:
            stop = start + 2000
            for sep in ("\n\n", "\n", " ", "\t"):
                pos = text.rfind(sep, start + 600, stop + 1)
                if pos >= 0:
                    stop = pos
                    break
            else:
                # An oversized word may follow a short introductory line.
                pos = max(text.rfind(c, start + 1, stop + 1) for c in " \n\t")
                if pos > start:
                    stop = pos
        content = text[start:stop]
        if content.strip():
            yield start + len(content) - len(content.lstrip()), content.strip()
        start = stop


def records(path, project):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 * 1024**2:
        raise ValueError("expected a regular input file up to 64 MiB")
    data = path.read_bytes()
    tag = digest(data)
    text = data.decode("utf-8-sig")
    suffix = path.suffix.lower()
    if suffix in {".md", ".txt", ".py", ".js", ".ts", ".rs", ".go"}:
        for offset, chunk in document_chunks(text, suffix):
            yield tag, dict(id=f"{path.name}#{offset}", kind="document", source=path.name,
                            state="active", project=project, text=chunk, offset=offset)
    elif suffix == ".jsonl":
        for line in text.splitlines():
            if line.strip():
                yield tag, json.loads(line)
    elif suffix == ".json":
        obj = json.loads(text)
        if obj.get("project") != project or not isinstance(obj.get("records"), list):
            raise ValueError("invalid project data")
        for row in obj["records"]:
            yield tag, row
    else:
        raise ValueError("use Markdown, text, source code, MARM JSON or JSON Lines")


def build(database, project, inputs):
    """Publish a complete new snapshot only. Never overwrite a previous index."""
    database = Path(database)
    if not project.strip() or not inputs or database.exists() or database.is_symlink():
        raise ValueError("choose a project, sources and a new database path")
    with tempfile.TemporaryDirectory(dir=database.parent) as temp:
        staged = Path(temp) / "snapshot.db"
        with closing(sqlite3.connect(staged)) as db, db:
            db.executescript("""
                CREATE TABLE meta(schema_id TEXT, project TEXT, total INTEGER);
                CREATE TABLE docs(id TEXT PRIMARY KEY, body TEXT, origin TEXT, sha TEXT);
                CREATE VIRTUAL TABLE words USING fts5(id UNINDEXED, content);
                CREATE TABLE edges(src TEXT, rel TEXT, dst TEXT, id TEXT);
                CREATE INDEX edge_lookup ON edges(src, rel, id);
            """)
            count = seen = 0
            for path in inputs:
                for sha, row in records(path, project):
                    seen += 1
                    if seen > LIMIT or len(json.dumps(row)) > 262144:
                        raise ValueError("snapshot exceeds record limits")
                    if not validate({"project": project, "records": [row]}, project):
                        continue
                    if row.get("revoked") or row.get("superseded"):
                        continue
                    key = row["id"].casefold()
                    db.execute("INSERT INTO docs VALUES(?,?,?,?)",
                               (key, json.dumps(row, ensure_ascii=False), Path(path).name, sha))
                    db.execute("INSERT INTO words VALUES(?,?)",
                               (key, " ".join([row["id"], row["text"], *row.get("aliases", [])])))
                    if row["kind"] == "link":
                        db.execute("INSERT INTO edges VALUES(?,?,?,?)",
                                   (row["subject"].casefold(), row["predicate"], row["object"].casefold(), key))
                    count += 1
            if not count:
                raise ValueError("no active records")
            db.execute("INSERT INTO meta VALUES(?,?,?)", (SCHEMA, project, count))
        os.link(staged, database)
    return {"project": project, "records": count, "skipped": seen-count}


class Index:
    def __init__(self, database, project):
        path = Path(database)
        if path.is_symlink() or not path.is_file():
            raise ValueError("missing index")
        self.path = path.resolve(strict=True)
        self.project = project

    def open(self):
        db = sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True)
        try:
            db.execute("PRAGMA query_only=ON")
            if db.execute("SELECT schema_id,project FROM meta").fetchall() != [(SCHEMA, self.project)]:
                raise ValueError("wrong schema or project")
            return db
        except Exception:
            db.close()
            raise

    @staticmethod
    def evidence(db, key):
        data, origin, sha = db.execute("SELECT body,origin,sha FROM docs WHERE id=?", (key,)).fetchone()
        record = json.loads(data)
        return {"id": record["id"], "source": record["source"], "input": origin, "sha256": sha,
                "excerpt": record["text"][:800],
                **{k: record[k] for k in ("subject", "predicate", "object", "offset") if k in record}}

    def search(self, query, limit=5):
        return [hit for hit, _ in self.ranked(query, limit)]

    def ranked(self, query, limit=5):
        """Return ranked evidence and matching query terms, including alias matches."""
        if not isinstance(query, str) or len(query) > 1024 or type(limit) is not int or not 1 <= limit <= 20:
            raise ValueError("invalid search bounds")
        words = list(dict.fromkeys(re.findall(r"\w+", query)))
        if not 1 <= len(words) <= 32:
            raise ValueError("supply one to 32 search terms")
        expression = " OR ".join('"' + word + '"' for word in words)
        with closing(self.open()) as db:
            wanted = {w.casefold() for w in words}
            return [(self.evidence(db, key), wanted.intersection(re.findall(r"[^\W_]+", text.casefold())))
                    for key, text in db.execute(
                "SELECT id,content FROM words WHERE words MATCH ? ORDER BY rank,id LIMIT ?", (expression, limit))]

    def path_to(self, start, predicates):
        if (not isinstance(start, str) or not start.strip() or len(start) > 512
                or not isinstance(predicates, list) or not 1 <= len(predicates) <= 12
                or not all(isinstance(p, str) and 0 < len(p) <= 128 for p in predicates)):
            raise ValueError("expected a start and one to twelve predicates")
        frontier = [(start.casefold(), [], {start.casefold()})]
        with closing(self.open()) as db:
            for rel in predicates:
                following = []
                for node, trail, seen in frontier:
                    rows = db.execute("SELECT dst,id FROM edges WHERE src=? AND rel=? ORDER BY id LIMIT 1025",
                                      (node, rel))
                    for target, key in rows:
                        if target not in seen:
                            following.append((target, trail+[key], seen | {target}))
                        if len(following) > 1024:
                            raise ValueError("too many paths, narrow the request")
                frontier = following
            if len(frontier) > 20:
                raise ValueError("too many matching paths")
            return [[self.evidence(db, key) for key in trail] for _, trail, _ in frontier]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--project", required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--build", nargs="+", type=Path)
    action.add_argument("--search")
    action.add_argument("--path", nargs="+")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        if args.build:
            result = (build(args.database, args.project, args.build) if args.apply else
                      {"preview": True, "input_count": len(args.build)})
        else:
            index = Index(args.database, args.project)
            result = (index.search(args.search) if args.search is not None else
                      index.path_to(args.path[0], args.path[1:]))
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, sqlite3.Error, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
