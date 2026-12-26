"""Offline round trip. All mutations stay in a temporary project."""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile

from worker_port.contracts import LedgerError
from worker_port.local import LocalJobLedger

HERE = Path(__file__).resolve().parent
TASK = b'from pathlib import Path\nPath("note.txt").write_bytes(b"ready\\n")\n'
EXPECTED = {"note.txt": (hashlib.sha256(b"ready\n").hexdigest(), "100644")}


@contextmanager
def isolated_git():
    # Restore only these keys. Replacing the whole environment can drop
    # empty Git config values on Windows and break subsequent invocations.
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                         "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")):
        raise RuntimeError("Run the fixture outside a Git hook with default Git paths")
    settings = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    previous = {key: os.environ.get(key) for key in settings}
    try:
        os.environ.update(settings)
        yield
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


@contextmanager
def example(source=TASK):
    from worker_port import WorkerTransport
    with tempfile.TemporaryDirectory() as td, isolated_git():
        root = Path(td).resolve()
        repo = root / "sample"
        repo.mkdir()
        for args in (["init", "-q"], ["config", "core.autocrlf", "false"],
                     ["add", "note.txt"], ["-c", "user.name=alice", "-c", "user.email=alice",
                                            "commit", "-qm", "draft"]):
            if args[0] == "add":
                (repo / "note.txt").write_bytes(b"draft\n")
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
        ledger = LocalJobLedger(root / "jobs.db", [root])
        job = ledger.create(session_id="sample", workspace=repo, route={"target": "local"},
                            runtime={"mode": "reviewed-python"})
        transport = WorkerTransport(ledger, target={"target_id": "local",
                                    "policy_sha256": hashlib.sha256(b"demo-policy").hexdigest()},
                                    external_source="example")
        item = transport.prepare(job_id=job["job_id"], task_id="edit", goal_id=None,
                                 contract_sha256=hashlib.sha256(source).hexdigest(),
                                 harness="codex", declared_paths=["note.txt"], worktree_root=root)
        yield transport, item["receipt"]


def query(database, job, extra=()):
    """Exercise a real stdio subprocess with a small JSON-RPC client."""
    requests = [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
         "capabilities": {}, "clientInfo": {"name": "sample", "version": "1"}}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list"},
        {"id": 3, "method": "tools/call", "params": {"name": "worker_usage"}},
        {"id": 4, "method": "tools/call", "params": {"name": "worker_diagnostics"}},
        *extra]
    messages = "".join(json.dumps({"jsonrpc": "2.0", **m}) + "\n" for m in requests)
    result = subprocess.run([sys.executable, "-B", "-m", "worker_port.mcp", str(database), job],
                            input=messages.encode(), capture_output=True, check=True,
                            cwd=HERE, timeout=30)
    return [json.loads(line) for line in result.stdout.splitlines()]


def run():
    from worker_port.runtime import LocalWorker
    from worker_port.verifier import verify_changes
    from worker_port.usage import report

    with example() as (transport, receipt):
        binding = receipt["binding_id"]
        worker = LocalWorker(transport, binding, source=TASK)
        grant = worker.approve()  # Explicit host approval for this fixed fixture only.
        collected = worker.run(grant)
        try:
            worker.run(grant)
        except LedgerError:
            pass
        else:
            raise RuntimeError("grant replayed")
        verification = verify_changes(transport, binding, EXPECTED,
                                      check=lambda root: (root / "note.txt").read_bytes() == b"ready\n")
        job = receipt["job_id"]
        usage = report(transport.ledger.path, job)
        replies = query(transport.ledger.path, job)
        if (len(replies) != 4 or [r["id"] for r in replies] != [1, 2, 3, 4]
                or json.loads(replies[2]["result"]["content"][0]["text"]) != usage
                or json.loads(replies[3]["result"]["content"][0]["text"])["needs_review"]
                or usage["worker_attempts"] != 1 or usage["calls"] != 1
                or verification["snapshot_sha256"] != collected["snapshot_sha256"]
                or (Path(receipt["repository"]) / "note.txt").read_bytes() != b"draft\n"):
            raise RuntimeError("round trip mismatch")
        return {"source_unchanged": True, "replay_refused": True, "verification": verification,
                "mcp_tools": [x["name"] for x in replies[1]["result"]["tools"]], "usage": usage}


if __name__ == "__main__":
    if (HERE / "component.json").exists():
        raise SystemExit("For a single component run check_components.py. The demo needs the combined pack.")
    print(json.dumps(run(), indent=2))
