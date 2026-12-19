"""Exercise real settings, generated instructions and the optional event boundary."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts
from starlotus_adapter.packs import PackControls, RULES


@pytest.fixture(autouse=True)
def prefs(tmp_path, monkeypatch):
    path = tmp_path / "prefs" / "packs.json"
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(path))
    return path


def change(*args):
    assert parts.main([*args, "--apply", "--yes"]) == 0


def test_every_pack_and_profile(prefs):
    data = parts.catalog()
    assert set(RULES) == {row["id"] for row in data["parts"] if row["pack_files"]}
    for name, ids in data["profiles"].items():
        chosen = parts.select(data, ids)
        files = parts.assemble(ROOT, data, chosen)
        instructions = files["STARLOTUS.md"].decode()
        assert instructions.count("[auto]") == len(chosen)
        assert b"STARLOTUS.md" in files["START.md"]
        change("--profile", name, "--mode", "off")
        assert all(not PackControls("pi").allows(p["id"]) for p in chosen)
        change("--profile", name, "--mode", "reset")
        assert not PackControls("pi").settings


def test_event_hooks(prefs):
    for part in parts.catalog()["parts"]:
        key = part["id"]
        calls = []
        def hook():
            calls.append(key)
            return 17
        state = PackControls("codex")
        assert state.run(key, hook, relevant=False) is None
        assert state.run(key, hook) == 17
        for mode in ("off", "watch", "on", "reset"):
            change(key, "--mode", mode)
            state = PackControls("codex")
            state.run(key, hook, relevant=mode != "on")
            assert state.watching == ([key] if mode == "watch" else [])
        assert calls == [key] * 3


def test_preview_scope_and_reset(prefs, capsys):
    assert parts.main(["--profile", "communication", "--mode", "off"]) == 0
    assert parts.main(["--status"]) == 0
    assert not prefs.parent.exists()
    change("caveman", "--mode", "off")
    change("caveman", "--mode", "auto", "--harness", "pi-coding-agent")
    assert PackControls("pi").effective("caveman") == ("auto", "pi")
    assert PackControls("claude").effective("caveman") == ("off", "all")
    assert PackControls("pi").allows("humanizer")
    change("caveman", "--mode", "reset", "--harness", "pi")
    assert parts.main(["caveman", "--status", "--harness", "pi"]) == 0
    assert "caveman | off | all" in capsys.readouterr().out
    before = prefs.read_bytes()
    for args in [("--mode", "auto"), ("unknown", "--mode", "on"), ("--status", "--apply"),
                 ("guards", "--mode", "on", "--output", "bad.zip")]:
        assert parts.main(list(args)) == 2
        assert prefs.read_bytes() == before


@pytest.mark.parametrize("raw", ["{", "[]", '{"version":1,"modes":{"pi":{"guards":"bad"}}}'])
def test_bad_settings_are_preserved(prefs, raw):
    prefs.parent.mkdir()
    prefs.write_text(raw)
    assert parts.main(["guards", "--mode", "auto", "--apply", "--yes"]) == 2
    assert prefs.read_text() == raw


def test_strict_input(monkeypatch, tmp_path):
    from maintainer_inputs import require_input
    monkeypatch.setenv("STARLOTUS_REQUIRE_MAINTAINER_TESTS", "1")
    with pytest.raises(pytest.fail.Exception):
        require_input(tmp_path / "missing")
    require_input(tmp_path)


def test_standalone_cli(tmp_path, prefs):
    import subprocess
    tool = [sys.executable, "-I", "-B", str(ROOT / "installer/parts.py")]
    for args in (["--profile", "foundation"], ["--status", "--harness", "codex"]):
        result = subprocess.run(tool + args, cwd=tmp_path, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
    assert not prefs.exists()
