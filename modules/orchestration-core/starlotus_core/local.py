"""Bindings constructed by a trusted host, never from adapter-supplied commands."""
import hashlib
import json
import re
import sqlite3
from pathlib import Path


class SessionMemory:
    """FTS5 storage partitioned by the session and caller's sub-scope."""

    def __init__(self, path=None):
        if path is not None:
            path = Path(path)
            if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
                raise ValueError("supply a dedicated memory file")
        self.db = sqlite3.connect(path if path is not None else ":memory:")
        try:
            tables = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables and "star_session_v1" not in tables:
                raise ValueError("unrecognized memory database")
            self.db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS star_session_v1 "
                            "USING fts5(session UNINDEXED, scope UNINDEXED, record)")
        except Exception:
            self.db.close()
            raise

    def write(self, session, scope, rows):
        if len(rows) > 100 or any(not isinstance(row, dict) for row in rows):
            raise ValueError("invalid records")
        encoded = [json.dumps(row, ensure_ascii=False, sort_keys=True, allow_nan=False) for row in rows]
        if sum(len(r.encode()) for r in encoded) > 1048576:
            raise ValueError("memory batch too large")
        with self.db:
            self.db.executemany("INSERT INTO star_session_v1 VALUES (?,?,?)",
                                [(session, scope, r) for r in encoded])

    def search(self, session, scope, query):
        words = re.findall(r"\w+", query)
        if not words or len(words) > 32 or len(query) > 1024:
            raise ValueError("expected one to 32 terms")
        expr = " AND ".join('"' + word + '"' for word in words)
        return [json.loads(r[0]) for r in self.db.execute(
            "SELECT record FROM star_session_v1 WHERE session=? AND scope=? AND record MATCH ? "
            "ORDER BY rank,rowid LIMIT 100", (session, scope, expr))]


class LocalProposal:
    """Deliver checked Git patches for existing tracked files. No import or merge."""

    def __init__(self, transport, binding, worker, grant, expected, check):
        self.transport = transport
        self.binding = binding
        self.worker = worker
        self.grant = grant
        self.expected = {key: tuple(value) for key, value in expected.items()}
        if not callable(check):
            raise ValueError("host acceptance check required")
        self.check = check
        self.collected = None

    def run(self):
        self.collected = self.worker.run(self.grant)

    def inspect(self):
        from worker_port.verifier import verify_changes
        from worker_port.worker_transport import git

        checked = verify_changes(self.transport, self.binding, self.expected, check=self.check)
        if (self.collected["binding_id"] != self.binding
                or checked["snapshot_sha256"] != self.collected["snapshot_sha256"]):
            raise ValueError("changed worker snapshot")
        root = Path(self.transport.reconnect(self.binding)["receipt"]["worktree"])
        chunks = []
        for name in sorted(self.expected):
            literal = ":(literal)" + name
            if not git(root, "ls-tree", "-z", "HEAD", "--", literal, binary=True):
                raise ValueError("tracked changes only")
            chunks.append(git(root, "diff", "--binary", "--full-index", "--no-renames",
                              "--no-ext-diff", "--no-textconv", "--no-color", "HEAD", "--",
                              literal, binary=True))
        patch = b"".join(chunks)
        digest = hashlib.sha256(patch).hexdigest()
        if not patch or digest != self.collected["tracked_patch_sha256"]:
            raise ValueError("patch bytes changed")
        self._patch = patch
        return {"patch_reference": "sha256:" + digest, "source_hashes": dict(self.collected["files"]),
                "verification": {"status": "PASS", "applied": False, "snapshot": checked["snapshot_sha256"]}}

    def read_patch(self, reference):
        if self.inspect()["patch_reference"] != reference:
            raise ValueError("proposal reference changed")
        return self._patch
