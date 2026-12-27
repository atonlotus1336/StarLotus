"""The core must distinguish real worker evidence from an unbound operation."""
from pathlib import Path
from contextlib import contextmanager
from dataclasses import FrozenInstanceError
import sys
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "modules/worker-transport")]
from installer.lib.native_demo import OrchestrationCore, checked, envelope
from starlotus_core.local import LocalProposal
from starlotus_core.errors import CoreError
from demo import example, TASK, EXPECTED
from worker_port.runtime import LocalWorker

MODULE = ROOT / "modules/orchestration-core"
JOB = {"job_reference": "demo", "task": "edit", "context_reference": "sample",
       "capability_limits": {"apply_changes": False}}


def test_core_error_survives_context_manager_cleanup():
    @contextmanager
    def scope():
        yield

    error = CoreError("MCP_REQUEST_FAILED", "Search failed")
    with pytest.raises(CoreError) as caught:
        with scope():
            raise error
    assert caught.value is error and error.__traceback__ is not None
    assert error.public("search")["code"] == "MCP_REQUEST_FAILED"
    with pytest.raises(FrozenInstanceError):
        error.code = "OTHER"


def test_approved_proposal_real_bytes_and_recheck():
    with example() as (transport, receipt):
        binding = receipt["binding_id"]
        worker = LocalWorker(transport, binding, source=TASK)
        proposal = LocalProposal(transport, binding, worker, worker.approve(), EXPECTED,
                                 lambda root: (root / "note.txt").read_bytes() == b"ready\n")
        core = OrchestrationCore.from_module(MODULE)
        core.bind_worker("sample", JOB, proposal)
        op = "execution.omp.request"
        assert core.handle(envelope(op, JOB, "other"))["kind"] == "error"
        assert core.handle(envelope(op, dict(JOB, task="other")))["kind"] == "error"
        assert checked(core, op, JOB)["accepted"]
        assert core.handle(envelope(op, JOB))["kind"] == "error"
        payload = {"worker_reference": "worker-demo"}
        patch = checked(core, "execution.omp.patch", payload)
        assert patch["verification"]["status"] == "PASS"
        assert b"+ready" in proposal.read_patch(patch["patch_reference"])
        assert (Path(receipt["repository"]) / "note.txt").read_bytes() == b"draft\n"
        (Path(receipt["worktree"]) / "note.txt").write_bytes(b"changed\n")
        assert core.handle(envelope("execution.omp.patch", payload))["kind"] == "error"
        core.close()


def test_unbound_never_means_success():
    core = OrchestrationCore.from_module(MODULE)
    assert not checked(core, "execution.omp.request", JOB)["accepted"]
    result = checked(core, "execution.omp.patch", {"worker_reference": "worker-demo"})
    assert result["verification"]["status"] == "UNBOUND" and not result["source_hashes"]
    payload = dict(subject_reference="job", source_hashes={"sample": "a"*64},
                   gates=list(core.policy.required_promotion_gates))
    assert checked(core, "verification.run", payload)["decision"] == "HOLD"
    expected = dict(payload["source_hashes"])
    core.evidence_checks["job"] = lambda hashes, gates: hashes == expected
    assert checked(core, "verification.run", payload)["decision"] == "PASS"
    payload["source_hashes"]["sample"] = "b"*64
    assert checked(core, "verification.run", payload)["decision"] == "HOLD"
    core.close()


def test_memory_boundary_and_usage():
    core = OrchestrationCore.from_module(MODULE)
    checked(core, "memory.write", {"scope": "notes", "purpose": "demo", "records": [{"body": "violet"}]})
    query = dict(query="violet", scope="notes", purpose="demo")
    assert core.handle(envelope("memory.read", query, "other"))["payload"]["records"] == []
    assert not checked(core, "memory.read", dict(query, scope="other"))["records"]
    assert checked(core, "memory.read", query)["records"] == [{"body": "violet"}]
    record = dict(input_tokens=31, output_tokens=7, route_class="subscription")
    core.record_usage("op-1", **record)
    with pytest.raises(CoreError):
        core.record_usage("op-1", **record)
    result = checked(core, "provider.account", {"operation_reference": "op-1"})["accounting"]
    assert result["usage"]["input_tokens"] == 31 and result["total"]["provider_calls"] == 1
    assert checked(core, "provider.account", {"operation_reference": "missing"})["accounting"]["usage"] is None
    core.close()
