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
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(home/"reply.json"))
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


@pytest.mark.parametrize("setup", ["essentials", "advanced"])
def test_default_profiles_for_installed_levels(project, monkeypatch, setup):
    folder, run = project
    doc = folder/"STARLOTUS.md"
    plain = run("--setup", setup, apply=True)
    original = doc.read_bytes()
    assert "level" not in plain

    def ask(task, *flags):
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(task.encode())))
        return run("--assist", *flags)

    for level, task in enumerate(("describe this", "validate input", "find price",
                                  "debug this", "coordinate changes"), 1):
        reply, cap, hint, brief = app.assistance.PROFILES[level-1]
        fixed = run("--setup", setup, "--level", str(level), apply=True)
        assert fixed["selected"] == plain["selected"]
        text = doc.read_text(encoding="utf8")
        assert brief in text and f"{reply} reply tokens" in text and hint in text
        plan = ask(task)
        assert plan["level"] == level and not plan["automatic"]
        assert (plan["reply_tokens"], plan["guidance_limit"]) == (reply, cap)
        assert hint in plan["guidance"]
        assert plan == ask(task, "--skills", "--level-profile")
        auto = ask(task, "--level", "auto")
        assert auto["automatic"] and auto["guidance"] == plan["guidance"]
        assert auto["reply_tokens"] == reply
    run("--setup", setup, "--level", "auto", apply=True)
    assert ask("find price")["reply_tokens"] == 224
    assert ask("review code", "--reply-style", "off")["register"] is None
    run("--setup", setup, "--no-level", apply=True)
    assert doc.read_bytes() == original
    run("--setup", setup, "--level-profile", blocked=True)
    assert run("--rollback", apply=True)["level"] == "auto"


@pytest.mark.parametrize("mode", ["off", "watch", "document"])
def test_fixed_level_honors_saved_style(project, mode):
    folder, run = project
    (Path.home()/"reply.json").write_text(json.dumps({"version": 1, "modes": {"generic": mode}}))
    run("--setup", "essentials", "--level", "2", apply=True)
    text = (folder/"STARLOTUS.md").read_text(encoding="utf8")
    assert "160 reply tokens" in text and app.assistance.PROFILES[1][2] not in text
