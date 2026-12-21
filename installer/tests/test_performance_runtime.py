"""Exercise the actual verification worker from a separate pack export."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts
from starlotus_adapter.packs import PackControls

KEY = "performance-runtime"
sys.path.insert(0, str(ROOT / "modules" / KEY))
import runtime


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "my project"
    root.mkdir()
    data = b"Status: draft\n"
    (root / "note.txt").write_bytes(data)
    policy = tmp_path / "rules.json"
    policy.write_text(json.dumps(dict(file="note.txt", required=["ready"], forbidden=["draft"])))
    return root, policy, dict(file="note.txt", sha256=hashlib.sha256(data).hexdigest(),
                              before="draft", after="ready")


def invoke(*args, code=0):
    run = subprocess.run([sys.executable, "-IB", *args], capture_output=True, timeout=45)
    assert run.returncode == code, run.stderr
    return run.stdout.decode()


def test_exported_benchmark(tmp_path):
    catalog = parts.catalog()
    selected = parts.select(catalog, [KEY])
    assert [row["id"] for row in selected] == ["verified-execution", KEY]
    for name, raw in parts.assemble(ROOT, catalog, selected).items():
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    pack = tmp_path / "modules" / KEY
    assert "PASS" in invoke(pack / "runtime.py", "--self-test")
    data = json.loads(invoke(pack / "benchmark.py", "--samples", "4"))
    assert data["production_qualified"] is False
    assert data["timing"]["decisions_matched"] == 4
    assert data["timing"]["warm_starts"] == 1
    assert data["checks"]["cancellation"]["reaped"]
    assert data["checks"]["deadline"]["status"] == "timeout"
    assert data["checks"]["policy_change"] == data["checks"]["source_change"] == "stale"


def test_mixed_batch_and_one_shot(project):
    root, policy, change = project
    bad = dict(change, after="pending")
    with runtime.Session(root, policy) as session:
        assert session.check([bad])["status"] == "rejected"
        chosen = session.check([bad, change])
        assert (chosen["job"], chosen["selected"]) == (2, 1)
        proc = session.child
    assert proc.poll() is not None
    assert session.check([change]) == {"status": "closed"}
    with runtime.Session(root, policy, jobs=1) as session:
        assert session.check([change])["id"] == chosen["id"]
        assert session.child is None
    assert (root / "note.txt").read_bytes() == b"Status: draft\n"


def test_stale_during_dispatch(project):
    root, policy, change = project
    def altered(child, request, replies):
        runtime.exchange(child, request, replies)
        policy.write_bytes(policy.read_bytes() + b"\n")
    with runtime.Session(root, policy) as session:
        session._exchange = altered
        assert session.check([change]) == {"status": "stale"}
        assert session.child is None and session.closed


def test_broken_reply_no_retry(project):
    root, policy, change = project
    with runtime.Session(root, policy) as session:
        session._exchange = lambda child, request, replies: replies.put(
            dict(status="verified", job=99, id="f" * 64, selected=0))
        assert session.check([change]) == {"status": "unavailable"}
        assert session.generation == 1 and session.child is None
        del session._exchange
        assert session.check([change])["generation"] == 2


def test_invalid_and_cancelled_inputs(project):
    root, policy, change = project
    with runtime.Session(root, policy) as session:
        for value in ([], [change]*4, [dict(change, file="../note.txt")],
                      [dict(change, sha256="old")], [dict(change, extra=1)],
                      [dict(change, after="a"*runtime.LIMIT)]):
            assert session.check(value) == {"status": "blocked"}
        cancelled = threading.Event()
        cancelled.set()
        assert session.check([change], cancel=cancelled) == {"status": "cancelled"}
        assert session.generation == 0


def test_bounds(project):
    root, policy, _ = project
    for option in (dict(jobs=0), dict(jobs=True), dict(jobs=257), dict(idle=301),
                   dict(timeout=0), dict(timeout=float("nan")), dict(mode="watch"), dict(mode="off")):
        with pytest.raises(ValueError):
            runtime.Session(root, policy, **option)
    with pytest.raises(ValueError):
        runtime.Session(root, root / "note.txt")


def test_cli_privacy_and_modes(project, tmp_path):
    root, policy, change = project
    script = ROOT / "modules" / KEY / "runtime.py"
    good, bad = tmp_path / "one.json", tmp_path / "two.json"
    good.write_text(json.dumps(change))
    bad.write_text(json.dumps(dict(change, after="private text")))
    args = [script, "--project", root, "--policy", policy, "--requests", good, bad]
    raw = invoke(*args, code=1)
    assert "private text" not in raw
    assert [json.loads(line)["status"] for line in raw.splitlines()] == ["verified", "rejected"]
    for mode in ("off", "watch"):
        assert json.loads(invoke(script, "--mode", mode, code=2))["checked"] == 0


def test_host_controls(monkeypatch, tmp_path):
    prefs = tmp_path / "modes.json"
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(prefs))
    for key in (KEY, "verified-execution"):
        for mode in ("auto", "on", "off", "watch"):
            prefs.write_text(json.dumps({"version": 1, "modes": {"all": {key: mode}}}))
            controls = PackControls("codex")
            guidance = controls.guidance([KEY], "reuse a worker")
            assert bool(guidance) == (mode in ("auto", "on"))
            assert not controls.guidance([], "reuse a worker")
            assert bool(controls.guidance([KEY], "hello")) == (key == KEY and mode == "on")
