"""Private counters for explicitly configured hosts. No transcript or command storage."""
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import hmac
import os
from pathlib import Path
import secrets
import sqlite3

HOSTS = ("codex", "claude-code", "opencode", "pi", "cursor", "antigravity",
         "hermes", "workspace", "moa", "deepseek-harness")
IDS = {"codex": "CODEX_THREAD_ID", "claude-code": "CLAUDE_CODE_SESSION_ID",
       "hermes": "HERMES_SESSION_ID", "workspace": "HERMES_SESSION_ID",
       "moa": "HERMES_SESSION_ID"}
TOOLS = ("star_search", "star_path", "star_context", "auto_context")


def session_id(host, env):
    """A host adapter may explicitly pass its own stable, per-session identifier."""
    return env.get(IDS.get(host, ""), "") or env.get("STARLOTUS_SESSION_ID", "")


def enable(folder):
    """Owner action. A missing switch always disables collection."""
    folder = Path(folder)
    folder.mkdir(mode=0o700, exist_ok=True)
    with (folder / "enabled").open("xb") as handle:
        handle.write(secrets.token_bytes(32))


def record(folder, host, tool, matched, *, environ=None):
    if not folder or host not in HOSTS or tool not in TOOLS:
        return False
    env = os.environ if environ is None else environ
    if env.get("STARLOTUS_NO_METRICS") or env.get("PYTEST_CURRENT_TEST"):
        return False
    folder = Path(folder)
    switch = folder / "enabled"
    path = folder / "daily.sqlite"
    try:
        if folder.is_symlink() or switch.is_symlink() or path.is_symlink():
            return False
        key = switch.read_bytes()
        if len(key) != 32:
            return False
        day = datetime.now(timezone.utc).date().isoformat()
        raw = session_id(host, env)
        tag = hmac.new(key, (host + "\0" + day + "\0" + raw).encode(), hashlib.sha256).hexdigest() if raw else ""
        with closing(sqlite3.connect(path, timeout=0.25)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS counts(
                day TEXT, host TEXT, tool TEXT, session TEXT, calls INTEGER, hits INTEGER,
                PRIMARY KEY(day,host,tool,session))""")
            db.execute("""INSERT INTO counts VALUES(?,?,?,?,1,?)
                ON CONFLICT(day,host,tool,session) DO UPDATE SET
                calls=calls+1,hits=hits+excluded.hits""", (day, host, tool, tag, int(bool(matched))))
        return True
    except (OSError, sqlite3.Error):
        return False


def summary(folder):
    path = Path(folder) / "daily.sqlite"
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute("""SELECT day,host,sum(calls) calls,
            sum(hits) hits,count(DISTINCT nullif(session,'')) identified_sessions,
            sum(CASE WHEN session='' THEN calls ELSE 0 END) unlinked_calls,
            sum(CASE WHEN tool='auto_context' THEN calls ELSE 0 END) automatic
            FROM counts GROUP BY day,host ORDER BY day,host""")]


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--enable", action="store_true")
    args = parser.parse_args()
    if args.enable:
        enable(args.folder)
    print(json.dumps(summary(args.folder), indent=2))
