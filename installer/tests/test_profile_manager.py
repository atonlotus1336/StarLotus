"""Disposable profile and host checks. No live tools are connected."""
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts

SCRIPT = "modules/profile-manager/profiles.py"
CONFIG = "modules/profile-manager/example.json"
RAW = (ROOT / CONFIG).read_bytes()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


api = load("profile_manager", SCRIPT)


def yes(*_):
    return True


@pytest.fixture
def active():
    manager = api.Profiles(RAW)
    return manager, manager.switch(None, "writer", approve=yes)


def test_switch_and_restore(active):
    manager, writer = active
    manager.remember(writer, "draft", "private writer note")
    preview = manager.preview(writer, "reviewer")
    assert preview["removed"] == ["edit"]
    assert preview["changed"] == {"comment": ["allow", "ask"]}
    assert "private" not in json.dumps(preview)
    assert manager.view(writer)["profile"] == "writer"
    review = manager.switch(writer, "reviewer", approve=yes)
    assert manager.recall(review, "draft") is None
    manager.remember(review, "draft", "separate note")
    restored = manager.revert(review, approve=yes)
    assert manager.recall(restored, "draft") == "private writer note"
    for old in (writer, review, None):
        with pytest.raises(api.Blocked, match="stale_handle"):
            manager.invoke(old, "edit", authorize=yes, run=yes)
        with pytest.raises(api.Blocked):
            manager.recall(old, "draft")
    with pytest.raises(api.Blocked, match="no_previous"):
        manager.revert(restored, approve=yes)
    other = manager.switch(restored, "reviewer", approve=yes)
    assert manager.recall(other, "draft") == "separate note"


def test_copies_cannot_change_policy(active):
    manager, writer = active
    change = manager.preview(writer, "reviewer")
    change["tools"]["edit"] = "allow"
    review = manager.switch(writer, "reviewer", approve=yes)
    manager.view(review)["tools"]["edit"] = "allow"
    with pytest.raises(api.Blocked, match="tool_denied"):
        manager.invoke(review, "edit", authorize=yes, run=yes)


@pytest.mark.parametrize("tool", ["edit", "publish", "unknown"])
def test_no_tool_fallback(active, tool):
    manager, writer = active
    review = manager.switch(writer, "reviewer", approve=yes)
    calls = []
    with pytest.raises(api.Blocked, match="tool_denied"):
        manager.invoke(review, tool, authorize=lambda *a: calls.append(a), confirm=yes, run=yes)
    assert not calls


@pytest.mark.parametrize("invalid", [False, None, 1, "yes"])
def test_failed_switch_and_revert_keep_active_profile(active, invalid):
    manager, writer = active
    with pytest.raises(api.Blocked, match="switch_denied"):
        manager.switch(writer, "reviewer", approve=lambda _: invalid)
    review = manager.switch(writer, "reviewer", approve=yes)
    with pytest.raises(api.Blocked, match="switch_denied"):
        manager.revert(review, approve=lambda _: invalid)
    assert manager.view(review)["profile"] == "reviewer"
    assert manager.view(manager.revert(review, approve=yes))["profile"] == "writer"


def test_every_call_requires_host_and_fresh_confirmation(active):
    manager, writer = active
    review = manager.switch(writer, "reviewer", approve=yes)
    calls = []

    def run(*args):
        calls.append(args)

    manager.invoke(review, "comment", authorize=yes, confirm=yes, run=run)
    with pytest.raises(api.Blocked, match="confirmation_required"):
        manager.invoke(review, "comment", authorize=yes, run=run)
    with pytest.raises(api.Blocked, match="host_denied"):
        manager.invoke(review, "read", authorize=lambda *_: 1, run=run)
    decisions = iter([True, False])
    with pytest.raises(api.Blocked, match="host_denied"):
        manager.invoke(review, "comment", authorize=lambda *_: next(decisions), confirm=yes, run=run)
    assert calls == [("reviewer", "comment")]


def test_busy_during_dispatch(active):
    manager, writer = active

    def run(profile, tool):
        with ThreadPoolExecutor(max_workers=1) as executor:
            attempt = executor.submit(manager.switch, writer, "reviewer", approve=yes)
            with pytest.raises(api.Blocked, match="busy"):
                attempt.result(timeout=5)
        with pytest.raises(api.Blocked, match="busy"):
            manager.close()
        return profile

    assert manager.invoke(writer, "edit", authorize=yes, run=run) == "writer"
    assert manager.view(writer)["profile"] == "writer"


def test_session_and_close(active):
    manager, writer = active
    manager.remember(writer, "note", "session one")
    other = api.Profiles(RAW)
    fresh = other.switch(None, "writer", approve=yes)
    assert other.recall(fresh, "note") is None
    with pytest.raises(api.Blocked):
        other.view(writer)
    manager.close()
    with pytest.raises(api.Blocked, match="closed"):
        manager.view(writer)
    with pytest.raises(api.Blocked, match="closed"):
        manager.switch(None, "writer", approve=yes)


@pytest.mark.parametrize("mode", ["watch", "off"])
def test_no_activation(mode):
    manager = api.Profiles(RAW, mode=mode)
    with pytest.raises(api.Blocked, match="inactive"):
        manager.switch(None, "writer", approve=lambda _: pytest.fail("unexpected approval"))


@pytest.mark.parametrize("change", [
    {"version": True}, {"profiles": {}}, {"profiles": {"../bad": {}}},
    {"profiles": {"writer": {"role": "test", "tools": {"read": True}}}},
    {"profiles": {"writer": {"role": "test", "tools": {"*": "allow"}}}},
    {"profiles": {"writer": {"role": "test", "tools": {}, "command": "extra"}}},
    {"profiles": {"writer": {"role": "two\nlines", "tools": {}}}},
])
def test_invalid_settings(change):
    with pytest.raises(api.Blocked):
        api.Profiles(json.dumps(dict(json.loads(RAW), **change)).encode())


def test_duplicate_fields():
    with pytest.raises(api.Blocked, match="duplicate_key"):
        api.Profiles(RAW.replace(b'"read": "allow"', b'"read": "ask", "read": "allow"'))


def test_continuity_store_scoped_by_profile(active, tmp_path):
    handoff = load("continuity", "modules/session-continuity/continuity.py")
    manager, writer = active
    store = tmp_path.resolve() / "one-user-one-project"
    store.mkdir(mode=0o700)
    task = dict(task="page", artifacts={"draft": b"page eight"}, approved=True)
    handoff.handle(store, "pause", project=manager.view(writer)["profile"], harness="codex",
                   target="hermes", revision=0, brief=dict(goal="Review", scope="Read only",
                   done=[], pending=["Publish?"], next="Check spelling"), **task)
    review = manager.switch(writer, "reviewer", approve=yes)
    with pytest.raises(handoff.Hold, match="unknown_task"):
        handoff.handle(store, "resume", project=manager.view(review)["profile"],
                       harness="hermes", revision=1, **task)
    restored = manager.revert(review, approve=yes)
    result = handoff.handle(store, "resume", project=manager.view(restored)["profile"],
                            harness="hermes", revision=1, **task)
    assert result["brief"]["pending"] == ["Publish?"] and result["grants"] == []


def test_export_and_preview(tmp_path):
    cat = parts.catalog()
    files = parts.assemble(ROOT, cat, parts.select(cat, ["profile-manager"]))
    archive = tmp_path / "pack.zip"
    archive.write_bytes(parts.archive(files))
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts"
    assert "profile-manager [auto]" in (folder / "STARLOTUS.md").read_text(encoding="utf8")
    cmd = [sys.executable, "-I", "-B", str(folder / SCRIPT)]
    subprocess.run(cmd + ["--self-test"], check=True, cwd=folder)
    assert json.loads(subprocess.check_output(cmd + ["--demo"], cwd=folder))["simulation"]
    result = subprocess.check_output(cmd + ["--preview", CONFIG, "writer", "reviewer"], cwd=folder)
    assert json.loads(result)["removed"] == ["edit"]
    assert subprocess.run(cmd + ["--preview", CONFIG, "writer", "unknown"], cwd=folder).returncode == 2
