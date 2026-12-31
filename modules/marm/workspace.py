"""Incremental, explicitly scoped Python source evidence for coding prompts."""
import argparse
import ast
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from context import MAX_BYTES, encoded, terms, validate_request


def words(text):
    return terms(re.sub(r"([a-z])([A-Z])", r"\1 \2", text))


def source(root, name):
    path = Path(name)
    if (not name or path.is_absolute() or path.drive or "\\" in name or ":" in name
            or ".." in path.parts or path.suffix != ".py" or path.as_posix() != name):
        raise ValueError("use a relative Python path below the workspace")
    target = root / path
    if (target.resolve(strict=True) != target or not target.is_file()
            or not target.is_relative_to(root) or target.stat().st_size > 1_000_000):
        raise ValueError("expected a small regular file without links")
    return target.read_bytes()


def sections(data, path):
    text = data.decode("utf-8-sig")
    tree = ast.parse(text)
    lines = text.splitlines()
    functions = (ast.FunctionDef, ast.AsyncFunctionDef)
    parts = []
    for node in tree.body:
        if isinstance(node, functions):
            parts.append((node.name, node))
        elif isinstance(node, ast.ClassDef):
            methods = [(node.name+"."+m.name, m) for m in node.body if isinstance(m, functions)]
            parts.extend(methods or [(node.name, node)])
    for name, node in parts or [("", tree)]:
        start = getattr(node, "lineno", 1)
        end = getattr(node, "end_lineno", len(lines))
        calls = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr
                 for n in ast.walk(node) if isinstance(n, ast.Call)
                 and isinstance(n.func, (ast.Name, ast.Attribute))}
        yield (path, name, start, end, " ".join(words(path+" "+name)),
               " ".join(words("\n".join(lines[start-1:end]))), " ".join(sorted(calls)))


def check(db, root, project):
    if db.execute("SELECT * FROM scope").fetchall() != [(str(root), project, 1)]:
        raise ValueError("workspace or project mismatch")


def refresh(database, project, root, paths, remove=()):
    """One transaction. Unmentioned files remain enrolled, including missing ones."""
    root = Path(root).resolve(strict=True)
    dbpath = Path(database).absolute()
    if (not root.is_dir() or not project or not (paths or remove) or dbpath.is_symlink()
            or dbpath.resolve().is_relative_to(root) or set(paths) & set(remove)):
        raise ValueError("choose distinct files and a private database outside the workspace")
    changed = {}
    for name in sorted(set(paths)):
        data = source(root, name)
        changed[name] = (sha256(data).hexdigest(), data)
    fresh = not dbpath.exists()
    initial = {}
    if fresh:
        if remove:
            raise ValueError("unknown source")
        # Verify all input before creating a database. Keep the extracted rows for insertion.
        for name, (_, data) in changed.items():
            initial[name] = list(sections(data, name))
        os.close(os.open(dbpath, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    updated = 0
    with closing(sqlite3.connect(dbpath.as_uri()+"?mode=rw", uri=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if fresh:
            db.execute("CREATE TABLE scope(root, project, version)")
            db.execute("INSERT INTO scope VALUES(?,?,1)", (str(root), project))
            db.execute("CREATE TABLE files(path TEXT PRIMARY KEY, digest TEXT)")
            db.execute("CREATE VIRTUAL TABLE code USING fts5(path UNINDEXED, symbol UNINDEXED,"
                       "first UNINDEXED, last UNINDEXED, labels, body, calls UNINDEXED)")
        check(db, root, project)
        for name in set(remove):
            if not db.execute("DELETE FROM files WHERE path=?", (name,)).rowcount:
                raise ValueError("unknown source")
            db.execute("DELETE FROM code WHERE path=?", (name,))
        for name, (digest, data) in changed.items():
            if db.execute("SELECT digest FROM files WHERE path=?", (name,)).fetchone() == (digest,):
                continue
            db.execute("DELETE FROM code WHERE path=?", (name,))
            db.executemany("INSERT INTO code VALUES(?,?,?,?,?,?,?)",
                           initial.pop(name) if fresh else sections(data, name))
            db.execute("INSERT OR REPLACE INTO files VALUES(?,?)", (name, digest))
            updated += 1
        count, = db.execute("SELECT count(*) FROM files").fetchone()
    return dict(files=count, updated=updated, removed=len(set(remove)))


def lookup(database, project, root, prompt, limit=3, budget=MAX_BYTES, *, excerpts=None):
    validate_request(prompt, limit, budget)
    root = Path(root).resolve(strict=True)
    path = Path(database)
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected private source index")
    empty = dict(evidence=[], evidence_bytes=2)
    if prompt.lstrip().casefold().startswith("[no-context]"):
        return dict(reason="disabled", **empty)
    query = [w for w in words(prompt) if len(w) <= 64][:24]
    if not query:
        return dict(reason="no_match", **empty)
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        check(db, root, project)
        rows = db.execute("""SELECT path,symbol,first,last,labels,body,calls
            FROM code WHERE code MATCH ? ORDER BY bm25(code,0,0,0,0,7,1,0),path,first LIMIT 64""",
            (" OR ".join('"'+w+'"' for w in query),)).fetchall()
        wanted = set(query)
        scores = []
        for rank, row in enumerate(rows):
            name, symbol, first, last, labels, body, calls = row
            hits = wanted.intersection(labels.split()+body.split())
            exact = symbol and symbol.split(".")[-1].casefold() in prompt.casefold().split()
            if not exact and (len(hits) < min(2, len(wanted)) or
                              len(wanted) == 1 and not hits.intersection(labels.split())):
                continue
            score = 5*bool(exact) + 2*len(hits) + len(wanted.intersection(labels.split())) + 4/(1+rank)
            scores.append((-score, rank, row))
        if not scores:
            return dict(reason="weak_match" if rows else "no_match", **empty)
        candidates = [(r, "match") for _, _, r in sorted(scores)]
        top = candidates[0][0]
        leaf = top[1].split(".")[-1]
        if leaf and db.execute("SELECT count(*) FROM code WHERE symbol=? OR symbol GLOB ?",
                               (leaf, "*."+leaf)).fetchone()[0] == 1:
            neighbor = db.execute("""SELECT path,symbol,first,last,labels,body,calls FROM code
                WHERE instr(' '||calls||' ',?) AND (path!=? OR first!=?)
                ORDER BY symbol GLOB 'test_*' DESC, path,first LIMIT 1""",
                (" "+leaf+" ",top[0],top[2])).fetchone()
            if neighbor:
                candidates.insert(1, (neighbor, "possible caller"))
        results, seen = [], set()
        for row, relation in candidates:
            name, symbol, first, last = row[:4]
            if name in seen or (relation == "possible caller" and not results):
                continue
            seen.add(name)
            try:
                raw = source(root, name)
            except (OSError, ValueError, RuntimeError):
                return dict(reason="stale", **empty)
            digest = sha256(raw).hexdigest()
            if db.execute("SELECT digest FROM files WHERE path=?", (name,)).fetchone() != (digest,):
                return dict(reason="stale", **empty)
            # Rank and verify on every request. Reuse only the expensive line scoring.
            def extract():
                lines = raw.decode("utf-8-sig").splitlines()
                focus = max(range(first, last+1),
                            key=lambda i: len(wanted.intersection(words(lines[i-1]))), default=first)
                begin = max(first, focus-4)
                return begin, "\n".join(lines[begin-1:min(last, begin+17)])[:950]

            key = (digest, first, last, frozenset(wanted))
            begin, excerpt = extract() if excerpts is None else excerpts(key, extract)
            hit = dict(source=name, symbol=symbol, line=begin, sha256=digest,
                       relation=relation, excerpt=excerpt)
            if len(encoded(results+[hit])) <= budget:
                results.append(hit)
            elif not results:
                break
            if len(results) == limit:
                break
    return dict(reason="matched" if results else "budget", evidence=results,
                evidence_bytes=len(encoded(results)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database", type=Path)
    cli.add_argument("project")
    cli.add_argument("root", type=Path)
    sub = cli.add_subparsers(dest="mode", required=True)
    update = sub.add_parser("refresh")
    update.add_argument("files", nargs="*")
    update.add_argument("--remove", nargs="+", default=[])
    sub.add_parser("ask", help="read the coding question on stdin")
    args = cli.parse_args()
    answer = (refresh(args.database, args.project, args.root, args.files, args.remove)
              if args.mode == "refresh" else
              lookup(args.database, args.project, args.root, sys.stdin.buffer.read(16385).decode()))
    print(json.dumps(answer))
