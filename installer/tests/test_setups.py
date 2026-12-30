"""Two setup modes, with opt-in guidance and backward compatible receipts."""
import io
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import integrate as app


@pytest.fixture
def project(tmp_path, monkeypatch, capsys):
    home = tmp_path/"home"
    home.mkdir()
    folder = tmp_path/"project"
    folder.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(app.shutil, "which", lambda name: None)
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home/"prefs.json"))

    def run(*args, apply=False, blocked=False):
        argv = ["--project", str(folder), *args]
        if apply:
            argv += ["--apply", "--yes"]
        rc = app.main(argv)
        result = json.loads(capsys.readouterr().out)
        assert rc == (2 if blocked else 0), result
        return result

    return folder, run


def test_setup_and_restore(project, monkeypatch):
    folder, run = project
    doc = folder/"STARLOTUS.md"
    doc.write_bytes(b"Original\r\n")
    base = ["--setup", "essentials", "--level", "auto"]
    assert run(*base)["selected"] == sorted(app.BASE)
    assert not list(Path.home().iterdir())
    assert run(*base, apply=True)["setup"] == "essentials"
    first = doc.read_bytes()
    assert run(*base, apply=True)["result"] == "unchanged"
    assert run("--verify")["level"] == "auto"

    def ask(*opts, blocked=False):
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(b"find callers")))
        return run("--assist", *opts, blocked=blocked)

    assert ask()["level"] == 3
    assert ask("--level", "5", "--window", "1024")["level"] == 3
    assert doc.read_bytes() == first
    upgraded = run("--setup", "advanced", "--level", "4", apply=True)
    assert len(upgraded["selected"]) == 7 and not upgraded["core"]
    assert ask()["level"] == 4
    assert "level" not in run("--setup", "advanced", "--no-level")
    assert run("--setup", "essentials")["setup"] == "advanced"
    assert run("--setup", "essentials", "--only")["setup"] == "essentials"
    assert run("--rollback", apply=True)["setup"] == "essentials"
    assert doc.read_bytes() == first
    run("--detach", apply=True)
    assert doc.read_bytes() == b"Original\r\n"
    ask(blocked=True)


def test_legacy_custom_and_limits(project):
    folder, run = project
    original = run("--part", "icm", apply=True)
    assert "setup" not in original and "level" not in original
    run("--part", "icm", "--mode", "off", apply=True)
    saved = (folder/"STARLOTUS.md").read_bytes()
    result = run("--setup", "advanced", "--part", "caveman", "--level", "1", apply=True)
    assert result["preview_packs"] == ["caveman", "icm"]
    assert result["guidance"]["STARLOTUS.md"]["icm"] == "off"
    assert "level" not in run("--rollback", apply=True)
    assert (folder/"STARLOTUS.md").read_bytes() == saved
    for flags in (["--setup","essentials","--part","icm"], ["--level","1","--all"],
                  ["--setup","advanced","--verify"], ["--assist","--setup","advanced"]):
        run(*flags, blocked=True)


def test_advisory_marker_error_does_not_bypass_target_checks(project, monkeypatch):
    folder, run = project
    real = Path.is_dir

    def marker(path):
        if path.name == "antigravity":
            raise OSError("unavailable")
        return real(path)

    monkeypatch.setattr(Path, "is_dir", marker)
    run("--setup", "essentials", "--harness", "generic", apply=True)
    (folder/"STARLOTUS.md").write_bytes(b"modified")
    run("--verify", blocked=True)
    run("--assist", blocked=True)
