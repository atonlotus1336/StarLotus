"""Full kit boundaries and exported worker-pack regression checks."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

KIT = Path(__file__).resolve().parents[2]


class WorkerRecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "source"
        self.repo.mkdir()

    def test_exported_pack_uses_only_public_modules(self):
        bundle = self.root / "worker.zip"
        subprocess.run([sys.executable, "-B", str(KIT / "installer/parts.py"), "worker-transport",
                        "--output", str(bundle), "--apply", "--yes"], check=True, cwd=self.root)
        with zipfile.ZipFile(bundle) as z:
            self.assertFalse(any("system-snapshot" in f for f in z.namelist()))
            z.extractall(self.root)
        folder = self.root / "starlotus-parts/modules/worker-transport"
        provenance = json.loads((folder / "PROVENANCE.json").read_bytes())
        for name, expected in provenance["portable_sha256"].items():
            self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), expected)
        subprocess.run([sys.executable, "-B", str(folder / "verify.py"),
                        "WorkerPortTests.test_restart_keeps_binding_and_events",
                        "WorkerPortTests.test_capability_single_use_and_target_binding"],
                       check=True, cwd=self.root, timeout=120)

    def test_host_proof_has_no_unrestricted_fallback(self):
        import importlib
        from types import SimpleNamespace
        old = sys.path[:]
        self.addCleanup(setattr, sys, "path", old)
        sys.path.insert(0, str(KIT))
        sys.path.insert(0, str(KIT / "modules/orchestration-core"))
        proofs = importlib.import_module("starlotus_core.review.proofs")
        test = self.repo / "test_acceptance.py"
        test.write_text("def test_acceptance():\n    assert False\n")
        verifier = proofs.HostTestVerifier(self.repo, {"acceptance": proofs.HostCheck(
            test.name, hashlib.sha256(test.read_bytes()).hexdigest(), "Owned acceptance")}, {})
        budget = SimpleNamespace(tool_calls=0, limits={"max_tool_calls": 1}, remaining=lambda: 30)
        with patch.dict(sys.modules, {"starlotus_core.evidence_adapter": None}):
            with patch("subprocess.Popen", side_effect=AssertionError("unrestricted launch")):
                with self.assertRaisesRegex(ValueError, "CAPABILITY_REFUSED"):
                    verifier.verify({"blocking_proof": proofs.PROOF,
                                     "evidence": ["check:acceptance"]}, budget)

    def test_capability_single_use_and_target_binding(self):
        source = KIT / "system-snapshot/hermes-agent-self-evolution"
        if not source.is_dir():
            if os.getenv("STARLOTUS_REQUIRE_MAINTAINER_TESTS") == "1":
                self.fail("Full broker snapshot required")
            self.skipTest("Full broker comparison needs the maintainer snapshot")
        self.addCleanup(setattr, sys, "path", sys.path[:])
        sys.path.insert(0, str(source))
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from dataclasses import replace
        from prime_bridge.capability_policy import CapabilityPolicy, CapabilityDecision
        from prime_bridge.capability_ledger import CapabilityLedger, CapabilityLedgerError
        from prime_bridge.capability_broker import CapabilityBroker, CapabilityBrokerError
        decision = CapabilityDecision("fixture.action", "action", "auto", "fixture", "safe_action")
        policy = CapabilityPolicy(True, {decision.alias: decision}, 900, 4096, 4096)
        ledger = CapabilityLedger(self.root / "cap.sqlite3")
        arguments = policy.canonical_arguments({})
        def create():
            return ledger.create(job_id="a" * 32, profile="home", alias=decision.alias,
                                 decision=decision, arguments=arguments)
        for field in ("server", "tool"):
            record = create()
            class Client:
                async def call(self, *args, **kwargs):
                    raise AssertionError("drifted target dispatched")
            drifted = replace(policy, aliases={decision.alias: replace(decision, **{field: "different"})})
            broker = CapabilityBroker(drifted, ledger, Client())
            with self.assertRaisesRegex(CapabilityBrokerError, "binding"):
                asyncio.run(broker.handle({"job_id": "a" * 32, "profile": "home",
                    "alias": decision.alias, "arguments": {}, "request_id": record["request_id"]}))
        record = create()
        original = ledger.get
        barrier = Barrier(2)
        def overlapping_read(request_id):
            value = original(request_id)
            barrier.wait(timeout=5)
            return value
        def claim(_):
            try:
                ledger.authorize(record["request_id"], profile="home", job_id="a" * 32,
                                 argument_hash=arguments.digest)
                return "claimed"
            except CapabilityLedgerError:
                return "refused"
        with patch.object(ledger, "get", overlapping_read), ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(claim, range(2)))
        self.assertEqual(sorted(results), ["claimed", "refused"])
