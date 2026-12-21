"""Local, bounded measurements for a single enrolled project, host and profile."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import stat
import time
import threading

HERE = Path(__file__).resolve().parent
KEY = "execution-inspector"
HOSTS = ("codex", "hermes", "pi", "opencode", "claude-code", "cursor", "moa",
         "antigravity", "generic", "agents")
MODES = ("off", "watch", "auto", "on")
KINDS = ("request", "model", "tool", "review", "route", "lifecycle", "other")
TOOLS = ("read", "search", "write", "terminal", "other")
OUTCOMES = ("ok", "error", "denied", "review")
LIMIT = 4096


def require(ok):
    if not ok:
        raise ValueError("Invalid Inspector input")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(path):
    for node in (*reversed(path.parents), path):
        try:
            info = node.lstat()
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & 1024)
        if node == path and not stat.S_ISDIR(info.st_mode):
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    return path


def number(value):
    require(value is None or type(value) is int and 0 <= value <= 10**10)
    return value


def fields(kind, outcome, tool, ms, tokens_in, tokens_out, retry):
    require(type(kind) is str and kind in KINDS)
    require(type(outcome) is str and outcome in OUTCOMES and type(retry) is bool)
    label = tool if kind == "tool" and type(tool) is str and tool in TOOLS else "other"
    require(kind == "model" or (tokens_in is None and tokens_out is None))
    return kind, outcome, label, number(ms), number(tokens_in), number(tokens_out), retry


def account_mode(host):
    prefs = Path(os.environ.get("STARLOTUS_PACK_SETTINGS", Path.home() / ".starlotus/packs.json"))
    require(prefs.is_absolute())
    try:
        data = json.loads(checked(prefs).read_bytes())
    except FileNotFoundError:
        return "on"  # No account restriction. Keep the installed project mode.
    require(set(data) == {"version", "modes"} and data["version"] == 1)
    modes = data["modes"]
    return modes.get(host, {}).get(KEY, modes.get("all", {}).get(KEY, "on"))


class Inspector:
    """Create one observer per project/profile. The caller supplies a stable run handle."""

    def __init__(self, project, harness, profile="default", *, keep=512):
        require(harness in HOSTS and type(keep) is int and 1 <= keep <= LIMIT)
        require(type(profile) is str and 1 <= len(profile.strip()) <= 256)
        path = checked(Path(project).expanduser().absolute()).resolve(strict=True)
        require(path.is_dir())
        self.project = path
        self.host = harness
        self.keep = keep
        project_key = digest(os.fsencode(os.path.normcase(str(path))))
        self.store = Path.home() / ".starlotus/projects" / project_key
        key = digest(json.dumps([project_key, harness, profile]).encode())
        self.folder = Path.home() / ".starlotus/inspector" / key
        self.db = self.folder / "events.db"
        self.version = digest(Path(__file__).read_bytes())
        self.last_status = "idle"
        self._lock = threading.RLock()
        self._writer = None

    def mode(self):
        if os.path.lexists(self.store / "install.lock") or not self.project.is_dir():
            return "off"
        try:
            state = json.loads(checked(self.store / "project.json").read_bytes())["current"]
        except FileNotFoundError:
            return "off"
        if KEY not in state["roots"] or self.host not in state["hosts"]:
            return "off"
        require(state["files"]["modules/execution-inspector/inspector.py"] == self.version)
        if self.host == "claude-code":
            name = "CLAUDE.md"
        elif self.host in ("moa", "generic"):
            name = "STARLOTUS.md"
        elif self.host == "codex" and "AGENTS.override.md" in state["targets"]:
            name = "AGENTS.override.md"
        else:
            name = "AGENTS.md"
        mode = state["targets"][name]["modes"][KEY]
        return min((mode, account_mode(self.host)), key=MODES.index)

    def _connect(self, writing):
        checked(self.folder)
        if writing:
            self.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        for suffix in ("", "-journal", "-wal", "-shm"):
            checked(self.folder / ("events.db" + suffix))
        if writing and not self.db.exists():
            self.db.touch(mode=0o600, exist_ok=True)
        if writing and self._writer is not None:
            return self._writer
        db = sqlite3.connect(self.db.as_uri() + ("?mode=rw" if writing else "?mode=ro"),
                             uri=True, timeout=0.025, check_same_thread=False)
        try:
            db.execute("PRAGMA trusted_schema=OFF")
            if writing:
                require(db.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal")
                db.execute("PRAGMA synchronous=NORMAL")
                db.execute("PRAGMA wal_autocheckpoint=256")
                self._writer = db
            return db
        except Exception:
            db.close()
            raise

    def close(self):
        """Release the local writer. A later enabled event can reopen it."""
        with self._lock:
            if self._writer is not None:
                self._writer.close()
                self._writer = None

    def record(self, run, kind, *, outcome="ok", tool="other", ms=None,
               tokens_in=None, tokens_out=None, retry=False):
        """Return a status. Never interrupt the action being observed."""
        if not self._lock.acquire(blocking=False):
            return "busy"
        try:
            mode = self.mode()
            self.last_status = mode
            if mode == "auto" and kind in ("lifecycle", "other") and outcome == "ok":
                return "skipped"
            if mode not in ("off", "watch"):
                require(type(run) is str and 0 < len(run) <= 512)
                row = fields(kind, outcome, tool, ms, tokens_in, tokens_out, retry)
                with self._connect(True) as db:
                    db.execute("BEGIN IMMEDIATE")
                    db.execute("CREATE TABLE IF NOT EXISTS scope(id INTEGER PRIMARY KEY, salt BLOB)")
                    db.execute("INSERT OR IGNORE INTO scope VALUES(1,?)", (secrets.token_bytes(32),))
                    salt = db.execute("SELECT salt FROM scope WHERE id=1").fetchone()[0]
                    handle = digest(salt + run.encode())[:24]
                    db.execute("""CREATE TABLE IF NOT EXISTS events(
                        id INTEGER PRIMARY KEY AUTOINCREMENT, handle TEXT, stamp INTEGER,
                        kind TEXT, outcome TEXT, tool TEXT, ms INTEGER, inp INTEGER,
                        out INTEGER, retry INTEGER)""")
                    db.execute("INSERT INTO events VALUES(NULL,?,?,?,?,?,?,?,?,?)",
                               (handle, time.time_ns() // 1000000, *row))
                    db.execute("DELETE FROM events WHERE id <= (SELECT max(id)-? FROM events)",
                               (self.keep,))
                self.last_status = "recorded"
        except Exception:
            self.last_status = "unavailable"
        finally:
            self._lock.release()
        return self.last_status

    def snapshot(self):
        require(self.mode() in ("auto", "on"))
        if not self.db.exists():
            return []
        with closing(self._connect(False)) as db:
            rows = db.execute("""SELECT id,handle,stamp,kind,outcome,tool,ms,inp,out,retry
                               FROM events ORDER BY id DESC LIMIT ?""", (self.keep,)).fetchall()
        identifiers = {}
        result = []
        for idx, handle, stamp, kind, outcome, label, ms, inp, out, retry in reversed(rows):
            require(type(idx) is int and 0 < idx and type(stamp) is int and
                    0 <= stamp < 10**14 and retry in (0, 1))
            index = identifiers.setdefault(handle, len(identifiers) + 1)
            result.append([index, stamp, *fields(kind, outcome, label, ms, inp, out, bool(retry))])
        return result


def examples():
    # Synthetic elapsed times. No sample text or project access is required.
    return [
        [1, 1500, "model", "ok", "other", 1500, 400, 110, False],
        [1, 2100, "tool", "error", "read", 600, None, None, False],
        [1, 2800, "tool", "ok", "read", 700, None, None, True],
        [1, 4200, "model", "ok", "other", 1400, 300, 150, False],
        [2, 5200, "tool", "ok", "read", 200, None, None, False],
        [2, 6600, "model", "ok", "other", 1400, 320, 100, False],
    ]


def render(rows, demo=False):
    data = json.dumps({"demo": demo, "rows": rows}, allow_nan=False).replace("<", "\\u003c")
    template = (HERE / "dashboard.html").read_text(encoding="utf-8")
    require(template.count("__TRACE_DATA__") == 1)
    return template.replace("__TRACE_DATA__", data)


def self_test():
    require(sum(row[6] + row[7] for row in examples()[:4] if row[2] == "model") == 960)
    require("private" not in str(fields("tool", "error", "private", 12, None, None, False)))
    try:
        fields("model", "ok", "", -1, 12, 34, False)
    except ValueError:
        require("__TRACE_DATA__" not in render(examples(), True))
        print("PASS")
        return
    raise ValueError("Negative time accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--demo", action="store_true")
    choice.add_argument("--project", type=Path)
    choice.add_argument("--self-test", action="store_true")
    parser.add_argument("--harness", choices=HOSTS)
    parser.add_argument("--profile", default="default")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.output is None or args.output.suffix.lower() != ".html":
        parser.error("Choose a new --output file ending in .html")
    if args.project and not args.harness:
        parser.error("Supply the enrolled --harness")
    try:
        data = (examples() if args.demo else
                Inspector(args.project, args.harness, args.profile, keep=LIMIT).snapshot())
        page = render(data, args.demo).encode()
        path = checked(args.output.absolute())
        with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY |
                               getattr(os, "O_BINARY", 0), 0o600), "wb") as f:
            f.write(page)
        print(json.dumps(dict(events=len(data), demo=args.demo)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error, RuntimeError):
        print("Cannot export. Check enrollment, mode, storage and the new output path.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
