"""Host configuration round trips and genuine local stdio traffic, no live profile changes."""
import json
from pathlib import Path
import sys
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib.native_demo import build, checked, envelope, run, OrchestrationCore
from installer.lib.native import register, HOSTS


def test_end_to_end(tmp_path):
    result = run(tmp_path.resolve())
    assert result["restored"] and result["memory_after_restart"]
    assert result["ownership"] == ["G1", "G2"]
    assert result["live_host_verified"] is False


@pytest.mark.parametrize("host", HOSTS)
def test_native_attach_probe_reapply_detach(tmp_path, host):
    root = tmp_path.resolve()
    state = root / "private"
    state.mkdir(mode=0o700)
    db = root / "data.db"
    build(db, "Fern", [ROOT / "modules/marm/example.json"])
    ext = {"hermes": "yaml", "moa": "yaml", "pi": "ts", "codex": "toml"}.get(host, "json")
    config = root / ("settings." + ext)
    start = {"yaml": b'mcp_servers:\n  other:\n    command: echo\n',
             "toml": b'# preserve\r\n[other]\r\nname = "demo"\r\n',
             "json": b'{"other":true}\n'}.get(ext)
    if start:
        config.write_bytes(start)
    args = (host, config, state, db, "Fern")
    assert not register("attach", *args)["changed"]
    assert not list(state.iterdir())
    assert register("attach", *args, apply=True)["changed"]
    assert not register("attach", *args, apply=True)["changed"]
    result = register("probe", *args)
    assert result["tools"] == ["star_status", "star_search", "star_path"]
    assert result["host_verified"] is False
    changed = config.read_bytes()
    assert b"native_server.py" in changed
    config.write_bytes(changed + b"\n")
    with pytest.raises(ValueError):
        register("detach", *args, apply=True)
    assert config.read_bytes() == changed + b"\n"
    config.write_bytes(changed)
    assert register("detach", *args, apply=True)["changed"]
    assert (config.read_bytes() if config.exists() else None) == start
    assert not list(state.iterdir())


def test_do_not_replace_unowned_entry(tmp_path):
    state = tmp_path / "private"
    state.mkdir(mode=0o700)
    config = tmp_path / "settings.json"
    config.write_bytes(b'{"mcpServers":{"starlotus":{}}}')
    build(tmp_path / "settings.json.bak", "Fern", [ROOT / "modules/marm/example.json"])
    with pytest.raises(ValueError, match="in use"):
        register("attach", "cursor", config, state, config.parent / "settings.json.bak", "Fern", True)


def test_stdio_refusals(tmp_path):
    db = tmp_path / "data.db"
    build(db, "Fern", [ROOT / "modules/marm/example.json"])
    core = OrchestrationCore.for_project(db, "Fern")
    try:
        connect = dict(server_id="project", config_reference="local-index", approval_reference="host")
        assert checked(core, "mcp.connect", connect)["state"] == "probed"
        for tool, args in [("other", {}), ("star_search", {"query": "test", "database": "other"}),
                           ("star_path", {"start": "Fern", "predicates": []})]:
            result = core.handle(envelope("tool.invoke", dict(tool_id=tool, arguments=args, approval_reference="host")))
            assert result["kind"] == "error"
        assert core.handle(envelope("mcp.connect", dict(connect, config_reference="bad")))["kind"] == "error"
        assert "project" not in core.state.mcp_connections
    finally:
        core.close()
