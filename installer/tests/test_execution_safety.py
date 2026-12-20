"""Exercise the shipped clients offline. The worker host below is a test double."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
from types import ModuleType, SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
ROLES = ROOT / "modules/topology"
BATCH = ROOT / "modules/additive-parallel/prime_bridge/orca_adaptive_batch.py"


def inspector(*args):
    result = subprocess.run([sys.executable, "-B", str(ROLES / "inspect-runs.py"), *map(str, args)],
                            text=True, capture_output=True, timeout=15)
    assert not result.stderr
    return result.returncode, json.loads(result.stdout)


def profile(tmp_path, role, name):
    source = json.loads((ROLES / "topology-profiles.json").read_text(encoding="utf-8"))
    render = runpy.run_path(str(ROLES / "configure-topology.py"))["render"]
    dest = tmp_path / (name + ".json")
    dest.write_text(json.dumps(render(source, role, name)), encoding="utf-8")
    return dest


def test_layout_requires_one_owner_and_unique_names(tmp_path):
    first = profile(tmp_path, "solo", "main")
    second = profile(tmp_path, "second-pc", "worker")
    for pair in [(first, second), (first, profile(tmp_path, "vps", "remote"))]:
        code, data = inspector("--machine", pair[0], "--machine", pair[1])
        assert code == 0 and data["layout"]["storage_owners"] == 1
        assert data["layout"]["enabled"] == 0 and not data["layout"]["connectivity_tested"]
    assert inspector("--machine", second)[0] == 2
    for other in (first, profile(tmp_path, "solo", "another")):
        assert inspector("--machine", first, "--machine", other)[0] == 2
    changed = json.loads(second.read_text())
    changed["profile"]["gateway"]["authentication_required"] = False
    second.write_text(json.dumps(changed))
    assert inspector("--machine", first, "--machine", second)[0] == 2


def test_timeline_counts_and_redacts(tmp_path):
    log = tmp_path / "run"
    log.write_text('{"ms":20,"event":"model","tokens_in":50,"tokens_out":9,"machine":"studio"}\n'
                   '{"ms":35,"event":"tool"}\n{"ms":48,"event":"review"}\n')
    code, data = inspector("--events", log, "--machine", profile(tmp_path, "solo", "studio"))
    assert code == 0 and data["elapsed_ms"] == 28 and data["events"] == 3
    assert data["totals"] == dict(model=1, tool=1, review=1, error=0, tokens_in=50, tokens_out=9)
    assert "studio" not in json.dumps(data)
    assert inspector("--events", log, "--machine", profile(tmp_path, "solo", "other"))[0] == 2


@pytest.mark.parametrize("bad", [
    "", '{"event":"model","ms":true}', '{"event":"model","ms":1,"tokens_in":-1}',
    '{"event":"model","ms":0,"prompt":"private content"}',
    '{"event":"model","ms":2,"ms":3}', '{"ms":1,"event":"start","worker":"a"}',
    '{"ms":5,"event":"tool"}\n{"ms":1,"event":"review"}',
])
def test_invalid_trace_never_echoes_input(tmp_path, bad):
    src = tmp_path / "events"
    src.write_text(bad)
    code, data = inspector("--events", src)
    assert code == 2 and data["status"] == "INVALID"
    assert "private content" not in json.dumps(data)


@pytest.mark.parametrize("events,expected", [
    (["request"], "HOLD"), (["request", "unknown"], "HOLD"),
    (["request", "deny"], "REFUSED_BEFORE_START"),
    (["request", "start", "finish"], "OBSERVED"),
])
def test_inspector_never_grants_a_retry(tmp_path, events, expected):
    f = tmp_path / "run"
    f.write_text("\n".join(json.dumps(dict(event=e, ms=i, worker="a")) for i, e in enumerate(events)))
    code, data = inspector("--events", f)
    assert code == (1 if expected == "HOLD" else 0)
    assert data["status"] == expected and data["retry_authorized"] is False


def test_demo_holds_partial_batch():
    code, data = inspector("--demo")
    assert code == 1 and data["status"] == "HOLD" and data["workers"] == 2


@pytest.fixture
def stores(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "system"))
    monkeypatch.setenv("MEMORYWEAVER_DATA_DIR", str(tmp_path))
    from memoryweaver.models import MemoryRecord
    from memoryweaver.store.chroma import ChromaDBAdapter
    a, b = ChromaDBAdapter(tmp_path), ChromaDBAdapter(tmp_path)
    for key in ("alpha", "beta"):
        a.upsert(MemoryRecord(text=key, source_uri="demo", identity_key=key,
                              memory_type="decision", confidence="explicit",
                              timestamp=datetime.now(timezone.utc)))
    return a, b


def test_memory_batch_rollback_and_release(stores):
    a, b = stores
    with pytest.raises(TypeError):
        a._explicit.update(["alpha", "beta"], [{"wing": "new"}, None])
    assert not b.fetch_by_id("alpha").wing
    with pytest.raises(ValueError):
        a._explicit.update(["alpha", "beta"], [{}])
    b._explicit.update(["alpha", "beta"], [{"wing": "shared"}] * 2)
    assert [(a.fetch_by_id(k).text, a.fetch_by_id(k).wing) for k in ("alpha", "beta")] == [
        ("alpha", "shared"), ("beta", "shared")]
    with sqlite3.connect(a.db_path, timeout=0) as db:
        db.execute("BEGIN EXCLUSIVE")


def test_document_edit_recomputes_hash(stores):
    a, b = stores
    row = a.fetch_by_id("alpha")
    a._explicit.update(["alpha"], [row.to_chroma_doc()["metadata"]], ["changed"])
    assert b.fetch_by_id("alpha").content_hash != row.content_hash


def test_shared_record_keeps_peer_changes(stores):
    a, b = stores
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(client._explicit.update, ["alpha"], [patch])
                for client, patch in [(a, {"room": "blue"}), (b, {"wing": "north"})]]
        for job in jobs:
            job.result(timeout=10)
    stale = b.fetch_by_id("alpha").to_chroma_doc()["metadata"]
    a.delete_soft("alpha", revoked=True)
    b._explicit.update(["alpha"], [dict(stale, drawer="one")])
    row = a.fetch_by_id("alpha")
    assert (row.wing, row.room, row.text) == ("north", "blue", "alpha")
    assert row.revoked and row.superseded


@pytest.fixture
def batch(monkeypatch):
    # Supply only the three recipient-owned interfaces, never a real execution provider.
    pkg = "_fixture_worker"
    for name in ("", ".capability_broker", ".worker_transport", ".orchestration_capacity"):
        monkeypatch.setitem(sys.modules, pkg + name, ModuleType(pkg + name))
    class Refused(Exception):
        pass
    sys.modules[pkg + ".capability_broker"].CapabilityPreDispatchRefusal = Refused
    sys.modules[pkg + ".worker_transport"].normalize_orca_worker_show = None
    limits = sys.modules[pkg + ".orchestration_capacity"]
    limits.execution_capacity = lambda **kw: nullcontext()
    limits.OrchestrationCapacityError = RuntimeError
    spec = importlib.util.spec_from_file_location(pkg + ".batch", BATCH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("fault,index,status,stopped", [
    ("denied", 0, "FALLBACK", []), ("refused", 0, "FALLBACK", []),
    ("denied", 1, "HOLD", ["a"]), ("refused", 1, "HOLD", ["a"]),
    ("timeout", 0, "HOLD", []), ("timeout", 1, "HOLD", ["a"]),
    ("unbound", 0, "HOLD", []), ("unbound", 1, "HOLD", ["a"]),
    ("stop-lost", 1, "HOLD", ["a"]), ("poll", 2, "HOLD", ["a", "b"]),
])
def test_public_orca_batch_faults(batch, tmp_path, fault, index, status, stopped):
    calls, stops = [], []

    async def launch(request):
        child = request["arguments"]["task_id"]
        calls.append(child)
        if len(calls) - 1 == index:
            if fault == "refused":
                raise batch.CapabilityPreDispatchRefusal()
            if fault in ("timeout", "stop-lost"):
                raise TimeoutError
            if fault == "unbound":
                return {"status": "ok", "result": {}}
            return {"status": "denied"}
        return {"status": "ok", "result": {"binding_id": child}}

    def stop(child):
        stops.append(child)
        if fault == "stop-lost":
            raise TimeoutError
        return {"execution": {"lifecycle": "cancelled"}}

    def lost(_):
        raise TimeoutError

    def unexpected(*args, **kwargs):
        pytest.fail("no approval, proposal or integration on failure")

    result = asyncio.run(batch.execute_orca_adaptive_batch(
        service=SimpleNamespace(provider=SimpleNamespace(show=lost, stop=stop)),
        broker=SimpleNamespace(handle=launch), record={"job_id": "demo", "profile": "test"},
        harness="codex", task="fixture", workspace=tmp_path, qualification_reference="a"*64,
        units=[dict(child_session_id=k, allowed_paths=[k], task_packet={"packet_hash": k})
               for k in ("a", "b")], timeout_seconds=3, apply_proposal=unexpected,
        rollback_proposal=unexpected, verify_aggregate=unexpected, preauthorize=unexpected))
    assert result["status"] == status and not result["integration_authorized"]
    assert calls == ["a", "b"][:index+1] and stops == stopped
