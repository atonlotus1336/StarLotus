"""Publish a new compatible knowledge database without writing the attached snapshot."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from index import Index, SCHEMA, build

LEGACY = "lapart.knowledge.v1"
COLUMNS = {"docs": "id,body,origin,sha", "words": "id,content", "edges": "src,rel,dst,id"}


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(db, table):
    return db.execute(f"SELECT {COLUMNS[table]} FROM {table} ORDER BY rowid")


def validate(db, project):
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("damaged database")
    if db.execute("SELECT 1 FROM sqlite_master WHERE type IN ('trigger','view')").fetchone():
        raise ValueError("unexpected database objects")
    meta = db.execute("SELECT schema_id,project,total FROM meta").fetchall()
    count = db.execute("SELECT count(*) FROM docs").fetchone()[0]
    if len(meta) != 1 or meta[0][0] not in (LEGACY, SCHEMA) or meta[0][1:] != (project, count) or not count:
        raise ValueError("schema, project or count mismatch")
    if db.execute("SELECT count(*) FROM words").fetchone()[0] != count:
        raise ValueError("index count mismatch")
    for key, body, _, _ in rows(db, "docs"):
        record = json.loads(body)
        if (record["project"] != project or record["id"].casefold() != key or
                record["state"] != "active" or record.get("revoked") or record.get("superseded")):
            raise ValueError("invalid source record")
    return count


def migrate(source, target, project, additions=()):
    source, target = Path(source), Path(target)
    if source.is_symlink() or not source.is_file() or target.is_symlink() or target.exists():
        raise ValueError("require a regular source and a fresh destination")
    start = checksum(source)
    with tempfile.TemporaryDirectory(dir=target.parent) as td:
        staged = Path(td) / "new.db"
        with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as old:
            old.execute("PRAGMA query_only=ON")
            old.execute("BEGIN")
            original = validate(old, project)
            with closing(sqlite3.connect(staged)) as new:
                old.backup(new)
                with new:
                    new.execute("UPDATE meta SET schema_id=?", (SCHEMA,))
                for table in COLUMNS:
                    if list(rows(old, table)) != list(rows(new, table)):
                        raise ValueError("content parity failure")
                if additions:
                    extra = Path(td) / "extra.db"
                    stats = build(extra, project, additions)
                    if stats["skipped"]:
                        raise ValueError("inactive supplemental record")
                    with closing(Index(extra, project).open()) as addon, new:
                        for table, cols in COLUMNS.items():
                            marks = ",".join("?" for _ in cols.split(","))
                            new.executemany(f"INSERT INTO {table}({cols}) VALUES({marks})", rows(addon, table))
                        if addon.execute("SELECT 1 FROM sqlite_master WHERE type='table' "
                                         "AND name='passages'").fetchone():
                            new.execute("CREATE TABLE IF NOT EXISTS passages(id TEXT PRIMARY KEY, title TEXT)")
                            new.executemany("INSERT INTO passages(id,title) VALUES(?,?)",
                                            addon.execute("SELECT id,title FROM passages"))
                        new.execute("UPDATE meta SET total=total+?", (stats["records"],))
                total = validate(new, project)
                for table in COLUMNS:
                    # A supplemental source may append, never remove or alter an existing row.
                    with closing(rows(new, table)) as iterator:
                        if any(next(iterator, None) != row for row in rows(old, table)):
                            raise ValueError("source changed")
                new.execute("INSERT INTO words(words,rank) VALUES('integrity-check',1)")
                new.commit()
        with closing(Index(staged, project).open()) as verify:
            if validate(verify, project) != total:
                raise ValueError("reopen failed")
        if checksum(source) != start:
            raise ValueError("concurrent source change")
        result = dict(preserved=original, added=total-original, total=total, previous=start,
                      sha256=checksum(staged), schema=SCHEMA)
        os.link(staged, target)
        return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("target", type=Path)
    cli.add_argument("project")
    cli.add_argument("--add", type=Path, action="append", default=[])
    options = cli.parse_args()
    print(json.dumps(migrate(options.source, options.target, options.project, options.add)))
