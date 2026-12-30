"""Opt-in local session diary. No hooks, transcript access, background work or uploads."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
import sys
import time
from contextlib import closing, nullcontext

HOSTS = ("codex", "claude-code", "hermes", "moa", "pi", "opencode", "antigravity", "cursor",
         "deepseek-harness", "workspace")
ARMS = ("stock", "keyword", "essentials")
KINDS = ("ordinary", "scripted", "demo")
OUTCOMES = ("passed", "failed", "abandoned", "unverified")
CHOICES = ("voluntary", "requested", "automatic", "unused", "unavailable")
TARGET = 50


def init(path):
    # Exclusive creation even when the path is a symlink. Never modify a host configuration.
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE settings(key BLOB NOT NULL)")
        db.execute("INSERT INTO settings VALUES (?)", (secrets.token_bytes(32),))
        db.execute("""CREATE TABLE sessions(
            id TEXT PRIMARY KEY, host TEXT, arm TEXT, kind TEXT, model TEXT, normal_search INTEGER,
            started INTEGER, elapsed INTEGER, outcome TEXT, choice TEXT, review INTEGER, correct INTEGER)""")


def connect(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("initialize a private database first")
    if os.name == "posix" and path.stat().st_mode & 0o077:
        raise ValueError("session diary must be owner-only")
    return sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)


def alias(db, category, value):
    if not isinstance(value, str) or not value.strip() or len(value) > 512:
        raise ValueError("expected a stable identifier")
    key, = db.execute("SELECT key FROM settings").fetchone()
    return hmac.new(key, (category + "\0" + value.strip()).encode(), hashlib.sha256).hexdigest()


def start(db, session, host, arm, kind, model, normal_search, *, joined=False):
    if (host not in HOSTS or arm not in ARMS or kind not in KINDS or type(normal_search) is not bool):
        raise ValueError("invalid session conditions")
    key = alias(db, host, session)
    with (nullcontext() if joined else db):
        db.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,?,NULL,NULL,NULL,NULL,NULL)",
                   (key, host, arm, kind, alias(db, "model", model), normal_search, int(time.time())))


def finish(db, session, host, outcome, choice, review_seconds, citation, *, joined=False):
    if (host not in HOSTS or outcome not in OUTCOMES or choice not in CHOICES
            or type(review_seconds) is not int or review_seconds < 0
            or citation not in ("correct", "wrong", "unchecked")
            or (choice in ("unused", "unavailable") and citation != "unchecked")):
        raise ValueError("invalid outcome")
    key = alias(db, host, session)
    with (nullcontext() if joined else db):
        row = db.execute("SELECT started FROM sessions WHERE id=? AND elapsed IS NULL", (key,)).fetchone()
        if row is None:
            raise ValueError("unknown or already closed session")
        elapsed = int(time.time()) - row[0]
        if not 0 <= review_seconds <= elapsed:
            raise ValueError("review time exceeds session duration or clock moved backwards")
        correct = None if citation == "unchecked" else int(citation == "correct")
        written = db.execute("""UPDATE sessions SET elapsed=?,outcome=?,choice=?,review=?,correct=?
                                WHERE id=? AND elapsed IS NULL""",
                             (elapsed, outcome, choice, review_seconds, correct, key))
        if written.rowcount != 1:
            raise ValueError("concurrent update")


def report(db):
    hosts = {h: dict(closed=0, remaining=TARGET, open=0, excluded=0, arms={}) for h in HOSTS}
    for host, arm, kind, model, normal, seconds, outcome, choice, review, correct in db.execute(
            "SELECT host,arm,kind,model,normal_search,elapsed,outcome,choice,review,correct FROM sessions"):
        h = hosts[host]
        if kind != "ordinary" or not normal:
            h["excluded"] += 1
            continue
        if seconds is None:
            h["open"] += 1
            continue
        h["closed"] += 1
        h["remaining"] = max(0, TARGET - h["closed"])
        bucket = h["arms"].setdefault(arm, {}).setdefault(model[:16], dict(
            sessions=0, elapsed_seconds=0, review_seconds=0, citations_checked=0, citations_correct=0,
            outcomes=dict.fromkeys(OUTCOMES, 0), choices=dict.fromkeys(CHOICES, 0)))
        bucket["sessions"] += 1
        bucket["elapsed_seconds"] += seconds
        bucket["review_seconds"] += review
        bucket["citations_checked"] += correct is not None
        bucket["citations_correct"] += correct or 0
        bucket["outcomes"][outcome] += 1
        bucket["choices"][choice] += 1
        available = bucket["sessions"] - bucket["choices"]["unavailable"]
        bucket["voluntary_rate"] = bucket["choices"]["voluntary"] / available if available else None
    for h in hosts.values():
        h["comparable_models"] = sorted(set(h["arms"].get("keyword", {}))
                                        & set(h["arms"].get("essentials", {})))
    return dict(scope="operator-reported, ordinary with normal search enabled", target_per_host=TARGET,
                hosts=hosts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database", type=Path)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="explicitly create a new private session diary")
    commands.add_parser("report")
    begin = commands.add_parser("start")
    end = commands.add_parser("finish")
    for parser in (begin, end):
        parser.add_argument("host", choices=HOSTS)
    begin.add_argument("arm", choices=ARMS)
    begin.add_argument("kind", choices=KINDS)
    begin.add_argument("model", help="non-secret model name and version")
    begin.add_argument("--normal-search", action="store_true")
    end.add_argument("outcome", choices=OUTCOMES)
    end.add_argument("choice", choices=CHOICES)
    end.add_argument("review_seconds", type=int)
    end.add_argument("citation", choices=("correct", "wrong", "unchecked"))
    args = cli.parse_args()
    if args.command == "init":
        init(args.database)
        return
    with closing(connect(args.database)) as db:
        if args.command == "report":
            print(json.dumps(report(db), indent=2))
            return
        print("Stable session ID (one line, never paste a transcript or token)", file=sys.stderr)
        session = sys.stdin.readline(514)
        if args.command == "start":
            start(db, session, args.host, args.arm, args.kind, args.model, args.normal_search)
        else:
            finish(db, session, args.host, args.outcome, args.choice, args.review_seconds, args.citation)


if __name__ == "__main__":
    main()
