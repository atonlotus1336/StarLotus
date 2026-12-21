"""Session continuity tests use disposable projects and the real translation adapters."""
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
sys.path.insert(0, str(ROOT / "modules/adapter-sdk"))
from installer import parts
from starlotus_adapter.manifest import HarnessManifest

SCRIPT = "modules/session-continuity/continuity.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


api = load("continuity", SCRIPT)


@pytest.fixture
def state(tmp_path):
    folder = tmp_path / "private"
    folder.mkdir(mode=0o700)
    common = dict(project="book", task="page-8", approved=True, artifacts={"proof": b"hidden bytes"})
    send = dict(common, harness="codex", target="hermes", revision=0,
                brief=dict(goal="Review caption", scope="Read only", done=["Spelling"],
                           pending=["Publish?"], next="Check lettering"))
    receive = dict(common, harness="hermes", revision=1)
    return folder.resolve(), send, receive


def adapter(name, cls):
    directory = Path("modules/adapters") / name
    manifest = HarnessManifest.load(ROOT / directory / "harness-manifest.json",
                                    catalog_path=ROOT / "modules/orchestration-protocol/operation-catalog.json")
    module = load(name + "_adapter", directory / (name + "_adapter.py"))
    return getattr(module, cls)(manifest)


def test_two_harnesses_and_private_inputs(state):
    folder, send, receive = state
    src = adapter("codex", "CodexAdapter")
    dst = adapter("hermes", "HermesOSAdapter")
    private = dict(transcript="private transcript", grants=["publish now"])
    start = src.translate_request(dict(notification="lifecycle", operation="session.continuity",
                                       input=private, thread=dict(id="thread-x", state="detached")))
    end = dst.translate_request(dict(operation="session.continuity", surface="home", payload=private,
                                     conversation="private-session", state="new"))
    saved = api.on_session(folder, start, **send)
    restored = api.on_session(folder, end, **receive)
    assert saved["state"] == "waiting" and restored["state"] == "claimed"
    assert restored["summary"] == saved["summary"]
    assert restored["task"] == "page-8" and restored["brief"] == send["brief"]
    assert "Publish?" in restored["summary"] and restored["grants"] == []
    raw = json.dumps(restored).encode() + b"".join(p.read_bytes() for p in folder.iterdir())
    for phrase in (b"hidden bytes", b"private transcript", b"publish now", b"private-session"):
        assert phrase not in raw
    assert api.handle(folder, "inspect", **dict(receive, revision=2)) == restored
    with pytest.raises(api.Hold, match="already_claimed"):
        api.handle(folder, "resume", **dict(receive, revision=2))


@pytest.mark.parametrize("change", [dict(project="other"), dict(task="other"), dict(revision=0),
                                     dict(revision=True), dict(harness="other"), dict(approved=1),
                                     dict(artifacts={}), dict(artifacts={"proof": b"changed"}),
                                     dict(artifacts={"other": b"hidden bytes"})])
def test_reject_then_retry(state, change):
    folder, send, receive = state
    api.handle(folder, "pause", **send)
    with pytest.raises(api.Hold):
        api.handle(folder, "resume", **dict(receive, **change))
    assert api.handle(folder, "resume", **receive)["revision"] == 2


@pytest.mark.parametrize("change", [dict(scope="Write access"), dict(goal="New goal"),
                                     dict(pending=[]), dict(done=[])])
def test_return_trip_preserves_boundaries(state, change):
    folder, send, receive = state
    api.handle(folder, "pause", **send)
    api.handle(folder, "resume", **receive)
    back = dict(send, harness="hermes", target="codex", revision=2)
    with pytest.raises(api.Hold):
        api.handle(folder, "pause", **dict(back, brief=dict(send["brief"], **change)))
    api.handle(folder, "pause", **back)
    assert api.handle(folder, "resume", **dict(receive, harness="codex", revision=3))["revision"] == 4


@pytest.mark.parametrize("change", [dict(transcript="secret"), dict(next="x\nbad"),
                                     dict(next="x"*321), dict(pending="bad")])
def test_invalid_brief_not_stored(state, change):
    folder, send, _ = state
    with pytest.raises(api.Hold):
        api.handle(folder, "pause", **dict(send, brief=dict(send["brief"], **change)))
    assert not list(folder.iterdir())


def test_recall_and_resubmit(state):
    folder, send, receive = state
    api.handle(folder, "pause", **send)
    with pytest.raises(api.Hold):
        api.handle(folder, "recall", **receive)
    owner = dict(receive, harness="codex")
    api.handle(folder, "recall", **owner)
    fresh = {"proof": b"new draft"}
    api.handle(folder, "pause", **dict(send, revision=2, artifacts=fresh))
    with pytest.raises(api.Hold):
        api.handle(folder, "resume", **receive)
    api.handle(folder, "resume", **dict(receive, revision=3, artifacts=fresh))
    with pytest.raises(api.Hold):
        api.handle(folder, "recall", **dict(owner, revision=4))


def test_only_one_claim(state):
    folder, send, receive = state
    api.handle(folder, "pause", **send)

    def attempt(_):
        try:
            return api.handle(folder, "resume", **receive)["state"]
        except api.Hold as exc:
            return str(exc)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(attempt, range(2))) == ["claimed", "stale_revision"]


def test_no_implicit_storage(state):
    folder, send, _ = state
    for mode in ("watch", "off"):
        assert api.handle(folder, "pause", mode=mode, **send) == {"state": mode}
    with pytest.raises(api.Hold):
        api.handle(folder, "pause", **dict(send, approved=False))
    assert not list(folder.iterdir())


def test_extracted_pack(tmp_path):
    cat = parts.catalog()
    files = parts.assemble(ROOT, cat, parts.select(cat, ["session-continuity"]))
    archive = tmp_path / "pack.zip"
    archive.write_bytes(parts.archive(files))
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts"
    assert "session-continuity [auto]" in (folder / "STARLOTUS.md").read_text(encoding="utf8")
    cmd = [sys.executable, "-I", "-B", str(folder / SCRIPT)]
    subprocess.run(cmd + ["--self-test"], check=True, cwd=folder)
    for case, expected in [("changed", "hold"), ("resume", "claimed")]:
        assert json.loads(subprocess.check_output(cmd + ["--demo", case], cwd=folder))["state"] == expected
