"""Exercise real reference adapters with local events. No installed clients required."""
import copy
import json
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MODULES = ROOT / "modules"
sys.path[:0] = [str(MODULES / "adapter-sdk"), str(MODULES / "adaptive-communication")]
sys.path[:0] = [str(ROOT), str(MODULES / "orchestration-core")]
from starlotus_core import OrchestrationCore
from starlotus_adapter import HarnessManifest, UniversalHarnessBridge
from communication import configure, harness_id
from adapter import prepare_reply


def load(path):
    spec = importlib.util.spec_from_file_location("communication_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("name", ["hermes", "codex", "claude-code", "moa",
                                  "opencode", "pi", "antigravity", "cursor"])
def test_reference_adapter(tmp_path, name, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path / "packs.json"))
    folder = MODULES / "adapters" / name
    manifest = HarnessManifest.load(
        folder / "harness-manifest.json",
        catalog_path=MODULES / "orchestration-protocol/operation-catalog.json",
    )
    assert harness_id(manifest.name) == name
    meta = json.loads((folder / "harness-manifest.json").read_text(encoding="utf-8"))["adapter"]
    host = getattr(load(folder / meta["entrypoint"]), meta["class"])(manifest)
    event = load(folder / "conformance_driver.py").make_event
    state = tmp_path / "reply.json"
    hints = []
    msg = event("message.submit", {"role": "user", "content": "How do I install this?"}, "demo", "active")
    before = copy.deepcopy(msg)
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(state))
    bridge = UniversalHarnessBridge(
        manifest=manifest, adapter=host, core=OrchestrationCore.from_module(MODULES / "orchestration-core")
    )
    # A message before session creation is rejected and must not trigger styling.
    assert not bridge.dispatch(msg).reply_hint
    created = bridge.dispatch(event("session.create", {"client_session_id": "demo"}, "demo", "new"))
    assert not created.reply_hint
    first = bridge.dispatch(msg)
    assert "STRICT" in first.reply_hint
    assert first.local_response["reply_hint"] == first.reply_hint
    assert "reply_hint" not in first.envelope and "reply_hint" not in first.envelope["payload"]
    assert first.provider_accounting["provider_calls"] == 0
    assert msg == before and not state.exists()
    from installer import parts
    add = []
    bridge.add_context = add.append
    guided = event("message.submit", {"role": "user", "content": "Compare options"}, "demo", "active")
    result = bridge.dispatch(guided)
    assert result.pack_context and result.reply_hint in add[-1]
    assert result.pack_context[0] in add[-1] and "pack_context" not in result.envelope
    def mode(key, value):
        assert parts.main([key, "--mode", value, "--harness", name, "--apply", "--yes"]) == 0
    mode("reasoning-shapes", "watch")
    mode("adaptive-communication", "off")
    result = bridge.dispatch(guided)
    assert not result.pack_context and not result.reply_hint and len(add) == 1
    assert result.watching == ("reasoning-shapes",)
    prepare_reply(host, msg, add.append, registry=state)
    assert len(add) == 1
    mode("adaptive-communication", "reset")
    mode("writing-standard", "off")
    assert not bridge.dispatch(msg).reply_hint
    assert bridge.dispatch(guided).reply_hint
    mode("writing-standard", "reset")
    mode("reasoning-shapes", "on")
    assert bridge.dispatch(msg).pack_context
    mode("reasoning-shapes", "off")
    assert not bridge.dispatch(guided).pack_context
    bridge.add_context = None
    request = prepare_reply(host, msg, hints.append, registry=state)
    assert len(hints) == 1 and "STRICT" in hints[0]
    assert msg == before and request == host.translate_request(before)
    configure(state, name, "doc", apply=True)
    prepare_reply(host, msg, hints.append, registry=state)
    assert "FLAVORED" in hints[1]
    assert "FLAVORED" in bridge.dispatch(msg).reply_hint
    tool = event("message.submit", {"role": "assistant", "content": "text"}, "demo", "active")
    prepare_reply(host, tool, hints.append, registry=state)
    assert not bridge.dispatch(tool).reply_hint
    configure(state, name, "off", apply=True)
    prepare_reply(host, msg, hints.append, registry=state)
    assert len(hints) == 2
    disabled = bridge.dispatch(msg)
    assert not disabled.reply_hint and "reply_hint" not in disabled.local_response
    state.write_text("broken", encoding="utf-8")
    assert not bridge.dispatch(msg).reply_hint
    state.unlink()
    monkeypatch.setattr("starlotus_adapter.bridge._ROUTER", tmp_path / "absent.py")
    assert not bridge.dispatch(msg).reply_hint


def test_default_user_preferences(tmp_path, monkeypatch):
    from communication import route
    monkeypatch.delenv("STARLOTUS_REPLY_REGISTRY", raising=False)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    prefs = tmp_path / ".starlotus" / "reply.json"
    assert route("How do I install?", "codex")["register"] == "procedure"
    assert not prefs.exists()
    configure(None, "codex", "off", apply=True)
    before = prefs.read_bytes()
    assert not route("Status", "codex")["hint"]
    assert route("Status", "pi")["register"] == "terse"
    assert prefs.read_bytes() == before
