"""Offline component checks. Select e.g. Broker or run all in the combined pack."""
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from demo import TASK, EXPECTED, example, query, run
from worker_port.contracts import LedgerError
from worker_port.local import LocalJobLedger, LocalTool


class Owner(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "repo").mkdir()
        self.db = LocalJobLedger(self.root / "local.db", [self.root])
        self.job = self.create()

    def create(self):
        return self.db.create(session_id="demo", workspace=self.root / "repo",
                              route={"mode": "local"}, runtime={"host": "demo"})["job_id"]


class Broker(Owner):
    def test_default_denial_and_unknown_alias(self):
        from worker_port.broker import CapabilityBroker
        tools = {"count": LocalTool("local", "count-v1", len)}
        with self.assertRaises(LedgerError):
            CapabilityBroker(self.db, self.job, tools).approve("count", {})
        with self.assertRaises(LedgerError):
            CapabilityBroker(self.db, self.job, tools, allowed=["other"])

    def test_revoke_scope_and_replay(self):
        from worker_port.broker import CapabilityBroker
        def broker(job, version="count-v1"):
            return CapabilityBroker(self.db, job, {"count": LocalTool("local", version, len)},
                                    allowed=["count"])
        host = broker(self.job)
        grant = host.approve("count", {})
        for other, args in [(broker(self.create()), {}), (broker(self.job, "count-v2"), {}),
                            (host, {"different": 1})]:
            with self.assertRaises(LedgerError):
                other.call(grant, "count", args)
        host.revoke(grant)
        with self.assertRaises(LedgerError):
            host.call(grant, "count", {})
        grant = host.approve("count", {})
        self.assertEqual(host.call(grant, "count", {}), 0)
        with self.assertRaises(LedgerError):
            host.call(grant, "count", {})


class Verifier(unittest.TestCase):
    def test_reject_wrong_output_mode_failed_check_and_mutation(self):
        from worker_port.verifier import verify_changes
        with example() as (transport, receipt):
            binding = receipt["binding_id"]
            file = Path(receipt["worktree"]) / "note.txt"
            file.write_bytes(b"ready\n")
            for plan in [{}, {"note.txt": ("a"*64, "100644")},
                         {"note.txt": (EXPECTED["note.txt"][0], "100755")}]:
                with self.assertRaises(LedgerError):
                    verify_changes(transport, binding, plan)
            with self.assertRaises(LedgerError):
                verify_changes(transport, binding, EXPECTED, check=lambda _: False)
            result = verify_changes(transport, binding, EXPECTED)
            self.assertFalse(result["import_authorized"] or result["check_passed"])
            def mutate(_):
                file.write_bytes(b"later\n")
                return True
            with self.assertRaises(LedgerError):
                verify_changes(transport, binding, EXPECTED, check=mutate)


class Runtime(unittest.TestCase):
    def test_pinned_source_and_grant(self):
        from worker_port.runtime import LocalWorker
        with example() as (transport, receipt):
            binding = receipt["binding_id"]
            with self.assertRaises(LedgerError):
                LocalWorker(transport, binding, source=b"pass")
            worker = LocalWorker(transport, binding, source=TASK)
            with self.assertRaises(LedgerError):
                worker.run("unknown")
            grant = worker.approve()
            worker.revoke(grant)
            with self.assertRaises(LedgerError):
                worker.run(grant)
            self.assertEqual(worker.run(worker.approve())["files"]["note.txt"], EXPECTED["note.txt"][0])
            self.assertEqual((Path(receipt["repository"]) / "note.txt").read_bytes(), b"draft\n")

    def test_failed_process_is_not_relaunched(self):
        from worker_port.runtime import LocalWorker
        from worker_port.usage import report
        source = b"raise SystemExit(7)"
        with example(source) as (transport, receipt):
            worker = LocalWorker(transport, receipt["binding_id"], source=source)
            with self.assertRaisesRegex(LedgerError, "code 7"):
                worker.run(worker.approve())
            with self.assertRaisesRegex(LedgerError, "already attempted"):
                worker.run(worker.approve())
            data = report(transport.ledger.path, receipt["job_id"])
            self.assertEqual(data["worker_attempts"], 1)
            self.assertEqual(data["worker_errors"], 1)
            self.assertTrue(data["needs_review"])

    def test_timeout(self):
        from worker_port.runtime import LocalWorker
        from worker_port.usage import report
        source = b"import time\ntime.sleep(15)"
        with example(source) as (transport, receipt):
            worker = LocalWorker(transport, receipt["binding_id"], source=source, timeout=1)
            with self.assertRaisesRegex(LedgerError, "timed out"):
                worker.run(worker.approve())
            data = report(transport.ledger.path, receipt["job_id"])
            self.assertEqual(data["timeouts"], 1)
            self.assertGreaterEqual(data["elapsed_ms"], 900)


class Usage(Owner):
    def test_read_only_scope_and_unknown_job(self):
        from worker_port.usage import report
        before = hashlib.sha256(self.db.path.read_bytes()).digest()
        data = report(self.db.path, self.job)
        self.assertFalse(data["needs_review"])
        self.assertNotIn(str(self.root), str(data))
        self.assertEqual(before, hashlib.sha256(self.db.path.read_bytes()).digest())
        with self.assertRaises(LedgerError):
            report(self.db.path, "other")
        with self.assertRaises(LedgerError):
            report(self.root / "missing", self.job)
        self.assertFalse((self.root / "missing").exists())

    def test_incomplete_work(self):
        from worker_port.usage import report
        with self.db._connect() as db:
            for kind in ("claimed", "worker_started"):
                self.db._event(db, self.job, kind, {})
        data = report(self.db.path, self.job)
        self.assertEqual(data["unresolved_calls"], 1)
        self.assertEqual(data["unresolved_runs"], 1)
        self.assertTrue(data["needs_review"])
        self.assertFalse(report(self.db.path, self.create())["needs_review"])


class MCP(Owner):
    def test_stdio(self):
        replies = query(self.db.path, self.job, [
            {"id": 5, "method": "tools/call", "params": {"name": "run"}},
            {"id": 6, "method": "tools/call", "params": {"name": "worker_usage",
                                                         "arguments": {"job": "other"}}}])
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4, 5, 6])
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual({t["name"] for t in replies[1]["result"]["tools"]},
                         {"worker_usage", "worker_diagnostics"})
        for reply in replies[2:4]:
            self.assertFalse(reply["result"]["isError"])
        for reply in replies[4:]:
            self.assertEqual(reply["error"]["code"], -32602)
        self.assertNotIn(self.job, str(replies))
        self.assertTrue(query(self.db.path, "missing")[2]["result"]["isError"])

    def test_lifecycle_and_bad_frames(self):
        from worker_port.mcp import Server, LIMIT
        server = Server(self.db.path, self.job)
        sink = io.BytesIO()
        server.serve(io.BytesIO(b"{\n" + b"x" * (LIMIT+1) + b'\n{"id":1,"jsonrpc":"2.0","method":"tools/list"}\n'), sink)
        self.assertEqual([json.loads(line)["error"]["code"] for line in sink.getvalue().splitlines()],
                         [-32700, -32700, -32002])


class RoundTrip(unittest.TestCase):
    def test_approved_worker(self):
        result = run()
        self.assertTrue(result["verification"]["check_passed"])
        self.assertFalse(result["verification"]["import_authorized"])
        self.assertTrue(result["replay_refused"])


if __name__ == "__main__":
    selection = Path(__file__).with_name("component.json")
    chosen = None
    if selection.exists():
        tests = {"mcp": "MCP", "broker": "Broker", "usage": "Usage",
                 "runtime": "Runtime", "verifier": "Verifier"}
        chosen = tests[json.loads(selection.read_bytes())["component"]]
    unittest.main(defaultTest=chosen)
