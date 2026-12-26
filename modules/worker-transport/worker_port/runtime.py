"""Opt-in local execution of a reviewed, fixed Python task in a prepared checkout."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time

from .broker import CapabilityBroker
from .contracts import LedgerError
from .local import LocalTool, _fingerprint


class LocalWorker:
    """Trusted single-process tasks only. Python isolated mode is not a sandbox."""

    def __init__(self, transport, binding, *, source: bytes, timeout=30):
        if not isinstance(source, bytes) or not 0 < len(source) <= 262144:
            raise LedgerError("supply a reviewed Python script up to 256 KiB")
        if type(timeout) is not int or not 1 <= timeout <= 300:
            raise LedgerError("invalid worker timeout")
        state = transport.reconnect(binding)
        receipt = state["receipt"]
        digest = hashlib.sha256(source).hexdigest()
        if receipt["contract_sha256"] != digest:
            raise LedgerError("task source differs from prepared contract")
        self._transport = transport
        self._binding = binding
        self._job = receipt["job_id"]
        self._source = source
        self._timeout = timeout
        target = LocalTool("worker", "python-v1", self._execute)
        self._broker = CapabilityBroker(transport.ledger, self._job, {"run": target}, allowed=["run"])
        self._args = {"binding": binding, "script": digest, "timeout": timeout,
                      "interpreter": _fingerprint([sys.executable, sys.version])}

    def approve(self):
        """Only the trusted host may call this after reviewing the script."""
        return self._broker.approve("run", self._args)

    def revoke(self, request_id):
        self._broker.revoke(request_id)

    def run(self, request_id):
        return self._broker.call(request_id, "run", self._args)

    def _execute(self, args):
        state = self._transport.reconnect(self._binding)
        if (state["lifecycle"] != "ready" or state["external_run_id"] is not None
                or state["receipt"]["job_id"] != self._job
                or hashlib.sha256(self._source).hexdigest() != args["script"]):
            raise LedgerError("refusing unready or externally owned work")
        root = Path(state["receipt"]["worktree"])
        if self._transport.collect(self._binding)["files"]:
            raise LedgerError("refusing to run over existing changes")
        # Claim before launching, including when several distinct grants race.
        ledger = self._transport.ledger
        with ledger._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM local_events WHERE job_id=? AND kind='worker_started'",
                          (self._job,)).fetchone():
                raise LedgerError("worker already attempted for this job")
            ledger._event(db, self._job, "worker_started", {"binding_id": self._binding})
        env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}
        start = time.monotonic_ns()
        outcome = "error"
        try:
            result = subprocess.run([sys.executable, "-I", "-B", "-"], input=self._source,
                                    cwd=root, env=env, timeout=args["timeout"],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if result.returncode:
                raise LedgerError(f"worker exited with code {result.returncode}")
            evidence = self._transport.collect(self._binding)
            outcome = "returned"
            return evidence
        except subprocess.TimeoutExpired:
            outcome = "timeout"
            raise LedgerError("worker timed out, review the worktree") from None
        finally:
            elapsed = (time.monotonic_ns() - start) // 1_000_000
            with ledger._connect() as db:
                ledger._event(db, self._job, "worker_run",
                              {"outcome": outcome, "elapsed_ms": elapsed})
