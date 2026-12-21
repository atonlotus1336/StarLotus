"""Isolated accounts and real translation adapters. No provider calls."""
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
KEY = "execution-inspector"
MOD = ROOT / "modules"
for folder in (ROOT, MOD / "adapter-sdk", MOD / "orchestration-core", MOD / KEY):
    sys.path.insert(0, str(folder))
from installer import integrate, parts
from starlotus_adapter import HarnessManifest, UniversalHarnessBridge
from starlotus_core import OrchestrationCore
from inspector import Inspector, render

SID = "not-for-the-report"
SET = dict(id=SID, state="active")
LAYOUTS = {
    "codex": ("CodexAdapter", "input", dict(thread=SET, notification="turn")),
    "pi": ("PiAdapter", "data", dict(session=SET, event="message")),
    "cursor": ("CursorAdapter", "input", dict(conversation_id=SID, session_state="active",
                                             hook_event_name="beforeSubmitPrompt")),
    "hermes": ("HermesOSAdapter", "payload", dict(conversation=SID, state="active", surface="home")),
    "claude-code": ("ClaudeCodeAdapter", "tool_input", dict(session_id=SID, session_state="active",
                                                           hook_event_name="UserPromptSubmit")),
    "opencode": ("OpenCodeAdapter", "payload", dict(session_id=SID, session_state="active",
                                                   hook="chat.message")),
    "moa": ("MoaAdapter", "content", dict(session=SET, phase="event")),
    "antigravity": ("AntigravityAdapter", "arguments", dict(session=SET, command="print")),
}


@pytest.fixture
def project(tmp_path, monkeypatch):
    home = tmp_path / "account"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(integrate.shutil, "which", lambda name: None)
    for name in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(name, str(home))
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home / "prefs.json"))
    path = tmp_path / "private project"
    path.mkdir()
    return path


def install(path, *args):
    assert integrate.main(["--project", str(path), "--part", KEY, *args, "--apply", "--yes"]) == 0


def connect(project, host):
    folder = MOD / "adapters" / host
    spec = spec_from_file_location("local_adapter", next(folder.glob("*_adapter.py")))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    value = HarnessManifest.load(folder / "harness-manifest.json",
                                 catalog_path=MOD / "orchestration-protocol/operation-catalog.json")
    adapter = getattr(module, LAYOUTS[host][0])(value)
    return UniversalHarnessBridge(manifest=value, adapter=adapter, project=project,
                                  core=OrchestrationCore.from_module(MOD / "orchestration-core"))


@pytest.mark.parametrize("host", LAYOUTS)
def test_adapter(project, host):
    install(project, "--harness", host)
    bridge = connect(project, host)
    recorder = bridge.inspector
    _, field, layout = LAYOUTS[host]
    def send(op, **payload):
        return bridge.dispatch(dict(layout, operation=op, **{field: payload}))
    send("session.create", client_session_id=SID)
    result = send("message.submit", role="user", content="private prompt")
    assert result.envelope["payload"]["accepted"] is True
    assert result.provider_accounting["provider_calls"] == 0
    assert recorder.last_status == "recorded"
    assert recorder.host == host
    assert any(row[2:4] == ["request", "ok"] for row in recorder.snapshot())
    assert b"private prompt" not in recorder.db.read_bytes()
    before = recorder.snapshot()
    for mode in ("watch", "off"):
        install(project, "--mode", mode)
        result = send("message.submit", role="user", content="another private prompt")
        assert result.envelope["payload"]["accepted"] is True
        assert recorder.last_status == mode
    install(project, "--mode", "on")
    assert recorder.snapshot() == before
    bridge.initialize(session_id="another")
    assert recorder.snapshot()[-1][2] == "lifecycle"
    bridge.shutdown(session_id="another", reason="finished")
    assert recorder._writer is None
    install(project, "--remove")
    assert recorder.record(SID, "model") == "off"


def test_missing_and_separate_profiles(project, tmp_path):
    first = Inspector(project, "codex", "first")
    assert first.record(SID, "request") == "off"
    assert not first.folder.exists()
    install(project, "--harness", "codex")
    assert first.record(SID, "request") == "recorded"
    other = Inspector(project, "codex", "second")
    assert other.snapshot() == [] and not other.folder.exists()
    assert other.record(SID, "model", tokens_in=5) == "recorded"
    assert len(first.snapshot()) == 1
    assert Inspector(project, "hermes").record(SID, "request") == "off"
    assert Inspector(tmp_path, "codex").record(SID, "request") == "off"
    assert connect(None, "codex").inspector is None


def test_settings_and_lock(project):
    install(project, "--harness", "moa")
    inspector = Inspector(project, "moa")
    prefs = Path(os.environ["STARLOTUS_PACK_SETTINGS"])
    for mode in ("watch", "off"):
        prefs.write_text(json.dumps(dict(version=1, modes={"all": {KEY: mode}})))
        assert inspector.record(SID, "model") == mode
    prefs.write_text("{")
    assert inspector.record(SID, "request") == "unavailable"
    prefs.unlink()
    (inspector.store / "install.lock").touch()
    assert inspector.record(SID, "model") == "off"
    assert not inspector.db.exists()


def test_rotation_and_privacy(project):
    install(project, "--harness", "hermes")
    obs = Inspector(project, "hermes", "private profile", keep=3)
    assert obs.record(SID, "model", ms=-5) == "unavailable"
    assert obs.record(SID, "model", tokens_in=True) == "unavailable"
    assert obs.record(SID, "secret detail") == "unavailable"
    assert not obs.db.exists()
    obs.record(SID, "tool", tool="write")
    obs.record(SID, "model", tokens_in=42, tokens_out=3)
    obs.record(SID, "tool", tool="private file", outcome="error")
    obs.record("second id", "tool", retry=True)
    rows = obs.snapshot()
    assert len(rows) == 3 and rows[0][6:8] == [42, 3] and rows[1][4] == "other"
    assert [r[0] for r in rows] == [1, 1, 2] and rows[2][-1]
    with sqlite3.connect(obs.db) as db:
        assert db.execute("SELECT count(*) FROM events").fetchone()[0] == 3
    obs.close()
    assert obs.snapshot() == rows
    for term in (SID, "private file", "second id", "private profile", "private project"):
        assert term not in render(rows) and term.encode() not in obs.db.read_bytes()
    for limit in (0, 4097, True):
        with pytest.raises(ValueError):
            Inspector(project, "hermes", keep=limit)


def test_busy_store_and_exception(project, monkeypatch):
    install(project, "--harness", "pi")
    bridge = connect(project, "pi")
    obs = bridge.inspector
    assert obs.record(SID, "request") == "recorded"
    db = sqlite3.connect(obs.db)
    try:
        db.execute("BEGIN IMMEDIATE")
        assert obs.record(SID, "request") == "unavailable"
    finally:
        db.close()
    def broken(_):
        raise RuntimeError("original private exception")
    monkeypatch.setattr(bridge.core, "handle", broken)
    with pytest.raises(RuntimeError, match="original private exception"):
        bridge.initialize(session_id=SID)
    assert obs.snapshot()[-1][3] == "error"
    obs.close()
    assert b"original private exception" not in obs.db.read_bytes()


def test_linked_store(project, tmp_path):
    install(project, "--harness", "codex")
    obs = Inspector(project, "codex")
    obs.folder.mkdir(parents=True)
    victim = tmp_path / "other"
    victim.write_bytes(b"untouched")
    os.link(victim, obs.db)
    assert obs.record(SID, "request") == "unavailable"
    assert victim.read_bytes() == b"untouched"


def test_exported_pack(project, tmp_path):
    install(project, "--harness", "generic")
    obs = Inspector(project, "generic")
    assert obs.record(SID, "model", tokens_in=190) == "recorded"
    cat = parts.catalog()
    root = tmp_path / "pack"
    for path, raw in parts.assemble(ROOT, cat, parts.select(cat, [KEY])).items():
        f = root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(raw)
    script = root / "modules" / KEY / "inspector.py"
    def run(*args, code=0):
        result = subprocess.run([sys.executable, "-IB", script, *args], cwd=root,
                                capture_output=True, timeout=20)
        assert result.returncode == code, (result.stdout, result.stderr)
        return result.stdout
    assert b"PASS" in run("--self-test")
    report = tmp_path / "report.html"
    assert json.loads(run("--project", project, "--harness", "generic",
                          "--output", report))["events"] == 1
    raw = report.read_bytes()
    run("--demo", "--output", report, code=2)
    assert raw == report.read_bytes() and SID.encode() not in raw
    assert json.loads(run("--demo", "--output", tmp_path / "demo.html"))["events"] == 6


def test_reuse_and_reopen(project):
    install(project, "--harness", "generic")
    inspector = Inspector(project, "generic", keep=8)
    assert inspector.record(SID, "request") == "recorded"
    writer = inspector._writer
    for i in range(16):
        assert inspector.record(SID, "tool", ms=i) == "recorded"
        assert inspector._writer is writer
    inspector.close()
    assert inspector.record(SID, "review") == "recorded"
    assert inspector._writer is not writer
    inspector.close()
    rows = inspector.snapshot()
    assert len(rows) == 8 and rows[0][5] == 9
