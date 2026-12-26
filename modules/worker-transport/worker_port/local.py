"""Optional SQLite owner for a standalone installation of the worker port."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Callable
import uuid

from .contracts import LedgerError, utc_now, validate_safe


def _encode(value):
    validate_safe(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _fingerprint(value):
    return hashlib.sha256(_encode(value).encode()).hexdigest()


def _name(field, value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", value):
        raise LedgerError(f"invalid {field}")
    return value


class LocalJobLedger:
    """One local owner database. Never initialize over another host's tables."""

    _name = staticmethod(_name)

    def __init__(self, path: Path, allowed_roots):
        self.allowed_roots = tuple(Path(p).resolve(strict=True) for p in allowed_roots)
        if not self.allowed_roots or not all(p.is_dir() for p in self.allowed_roots):
            raise LedgerError("explicit existing workspace roots required")
        path = Path(path)
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise LedgerError("expected a dedicated local ledger file")
        self.path = path.resolve()
        scope = _fingerprint(sorted({str(p) for p in self.allowed_roots}))
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables:
                if "starlotus_local_v1" not in tables:
                    raise LedgerError("incompatible ledger, supply the owning host's ledger instead")
                row = db.execute("SELECT scope FROM starlotus_local_v1").fetchone()
                if not row or row[0] != scope:
                    raise LedgerError("workspace roots changed")
                return
            db.execute("CREATE TABLE starlotus_local_v1 (scope TEXT NOT NULL)")
            db.execute("INSERT INTO starlotus_local_v1 VALUES (?)", (scope,))
            db.execute("""CREATE TABLE jobs (
                job_id TEXT PRIMARY KEY, session_id TEXT NOT NULL, workspace TEXT NOT NULL,
                route_hash TEXT NOT NULL, runtime_hash TEXT NOT NULL, status TEXT NOT NULL)""")
            db.execute("""CREATE TABLE local_events (
                job_id TEXT REFERENCES jobs, kind TEXT, payload TEXT, recorded_at TEXT)""")
            db.execute("""CREATE TABLE local_grants (
                request_id TEXT PRIMARY KEY, job_id TEXT REFERENCES jobs,
                binding TEXT NOT NULL, claimed INTEGER NOT NULL DEFAULT 0)""")

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _event(db, job_id, kind, payload):
        db.execute("INSERT INTO local_events VALUES (?,?,?,?)",
                   (job_id, _name("event", kind), _encode(payload), utc_now()))

    def create(self, *, session_id, workspace, route, runtime):
        repo = Path(workspace).resolve(strict=True)
        if not repo.is_dir() or not any(repo.is_relative_to(p) for p in self.allowed_roots):
            raise LedgerError("workspace outside allowed roots")
        if self.path.is_relative_to(repo):
            raise LedgerError("keep the ledger outside the source repository")
        if not all(isinstance(x, dict) and x for x in (route, runtime)):
            raise LedgerError("route and runtime descriptors required")
        job_id = uuid.uuid4().hex
        with self._connect() as db:
            db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,?)",
                       (job_id, _name("session", session_id), str(repo),
                        _fingerprint(route), _fingerprint(runtime), "created"))
            self._event(db, job_id, "created", {})
        return self.get(job_id)

    def get(self, job_id):
        with self._connect() as db:
            row = db.execute("SELECT * FROM jobs WHERE job_id=?", (job_id,)).fetchone()
        if not row:
            raise LedgerError("unknown job")
        workspace = Path(row["workspace"])
        if workspace.resolve(strict=True) != workspace or not any(
                workspace.is_relative_to(root) for root in self.allowed_roots):
            raise LedgerError("workspace identity changed")
        return dict(job_id=job_id, session_id=row["session_id"], workspace=str(workspace),
                    route={"fingerprint": row["route_hash"]},
                    runtime={"fingerprint": row["runtime_hash"]}, status=row["status"])

    def events(self, job_id):
        self.get(job_id)
        with self._connect() as db:
            rows = db.execute("SELECT * FROM local_events WHERE job_id=? ORDER BY rowid", (job_id,))
            return [dict(kind=r["kind"], payload=json.loads(r["payload"]),
                         recorded_at=r["recorded_at"]) for r in rows]


@dataclass(frozen=True)
class LocalTool:
    server: str
    tool: str
    handler: Callable[[dict], object]


class LocalBroker:
    """Trusted host issues an explicit one-use grant for a registered callback."""

    def __init__(self, ledger: LocalJobLedger, tools: dict[str, LocalTool]):
        self.ledger = ledger
        self._tools = {}
        for alias, target in tools.items():
            _name("server", target.server)
            _name("tool", target.tool)
            if not callable(target.handler):
                raise LedgerError("missing handler")
            self._tools[_name("alias", alias)] = target

    def _request(self, job_id, alias, arguments):
        job = self.ledger.get(job_id)
        target = self._tools.get(_name("alias", alias))
        if not target or not isinstance(arguments, dict):
            raise LedgerError("unregistered tool or invalid arguments")
        # Freeze the exact argument values before validating the grant.
        args = json.loads(_encode(arguments))
        binding = _fingerprint([job_id, job["session_id"], alias, target.server, target.tool, args])
        return target, args, binding

    def grant(self, job_id, alias, arguments):
        """Host-only approval boundary. Never call from a worker event handler."""
        _, _, binding = self._request(job_id, alias, arguments)
        request_id = uuid.uuid4().hex
        with self.ledger._connect() as db:
            db.execute("INSERT INTO local_grants(request_id,job_id,binding) VALUES (?,?,?)",
                       (request_id, job_id, binding))
            self.ledger._event(db, job_id, "granted", {"request_id": request_id, "alias": alias})
        return request_id

    def dispatch(self, request_id, job_id, alias, arguments):
        target, args, binding = self._request(job_id, alias, arguments)
        with self.ledger._connect() as db:
            changed = db.execute("""UPDATE local_grants SET claimed=1 WHERE request_id=?
                AND job_id=? AND binding=? AND claimed=0""", (request_id, job_id, binding))
            if changed.rowcount != 1:
                raise LedgerError("binding mismatch, unknown or consumed grant")
            self.ledger._event(db, job_id, "claimed", {"request_id": request_id})
        # Commit the claim before invoking the tool. A lost reply cannot trigger replay.
        try:
            result = target.handler(args)
        except Exception:
            with self.ledger._connect() as db:
                self.ledger._event(db, job_id, "handler_failed", {"request_id": request_id})
            raise
        with self.ledger._connect() as db:
            self.ledger._event(db, job_id, "handler_returned", {"request_id": request_id})
        return result
