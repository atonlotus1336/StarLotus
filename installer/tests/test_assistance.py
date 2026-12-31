"""Test local limits and host scope without model calls."""
import io
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib import assistance as a


@pytest.mark.parametrize("number,task", [
    (1, "describe this"),
    (2, "edit the parser"),
    (3, "find callers"),
    (4, "debug a regression"),
    (5, "coordinate across files"),
])
def test_adapt(number, task):
    result = a.select(task)
    assert result["level"] == number
    assert result["level_profile"] and result["guidance"] == a.PROFILES[number-1][3]
    assert result["reply_tokens"] == a.PROFILES[number-1][0]
    assert a.select(task, level_profile=False)["guidance"] == a.CARDS[number-1]
    assert a.select(task, "5", window=1024, used=200, reply=512)["level"] == 2
    assert a.select(task, "4", ceiling=1)["level"] == 4
    assert a.select(task, ceiling=1)["level"] == 1


@pytest.mark.parametrize("opts", [dict(level="0"), dict(window=191), dict(used=-1), dict(reply=0)])
def test_budget(opts):
    with pytest.raises(ValueError):
        a.select("test", **opts)


def test_calibration(tmp_path, monkeypatch):
    tag = "demo:1"
    digest = "a"*64
    calls = []

    def respond(endpoint, body=None):
        if endpoint == "tags":
            return {"models": [dict(name=tag, digest=digest)]}
        calls.append(body)
        question, answer = a.EXERCISES[len(calls)-1]
        assert body["messages"] == [dict(role="user", content=question)]
        return dict(model=tag, done=True, done_reason="length" if len(calls)==3 else "stop",
                    message=dict(content=json.dumps({"answer":answer})))

    monkeypatch.setattr(a, "local", respond)
    report = a.assess(tag)
    assert len(calls) == 5 and report["ceiling"] == 2
    file = tmp_path/"test.json"
    file.write_text(json.dumps(report))
    assert a.limit(file, tag) == 2
    digest = "b"*64
    with pytest.raises(ValueError):
        a.limit(file, tag)
    assert not any("tools" in q for q in calls)


def test_remote_refusal(monkeypatch):
    monkeypatch.setattr(a, "local", lambda route: {"models":[dict(name="hidden",remote_host="remote")]})
    for name in ("missing", "hidden", "remote:cloud"):
        with pytest.raises(ValueError):
            a.assess(name)


@pytest.fixture(autouse=True)
def isolated_host(tmp_path, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path/"packs.json"))
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(tmp_path/"reply.json"))


def test_scoped_event(tmp_path, monkeypatch):
    root = tmp_path/"project"
    root.mkdir()
    args = SimpleNamespace(hook_root=root, window=4096, used=10, reply=512, level=None,
                           model=None, assessment=None)

    def invoke(task, cwd=root):
        raw = json.dumps(dict(hook_event_name="UserPromptSubmit", cwd=str(cwd), prompt=task)).encode()
        monkeypatch.setattr(a, "sys", SimpleNamespace(stdin=SimpleNamespace(buffer=io.BytesIO(raw))))
        return a.hook(args)

    result = invoke("review sensitive example")
    assert a.PROFILES[3][2] in result["hookSpecificOutput"]["additionalContext"]
    assert "sensitive" not in str(result)
    assert invoke("[no-context] review") == invoke("review", tmp_path) == {}
    args.used = 4096
    assert not invoke("review")


def test_small_distribution(tmp_path):
    from zipfile import ZipFile

    bundle = tmp_path/"tools.zip"
    subprocess.run([sys.executable, "-B", "installer/kit.py", "bundle", "--essentials", "--apply",
                    "--yes", "--output", str(bundle)], cwd=ROOT, check=True)
    with ZipFile(bundle) as archive:
        assert not any("benchmarks/" in x for x in archive.namelist())
        archive.extractall(tmp_path)
    answer = subprocess.check_output([sys.executable, "-IBS", "installer/lib/assistance.py"],
                                     cwd=tmp_path/"StarLotus", input=b"find callers")
    plan = json.loads(answer)
    assert plan["level"] == 3 and plan["reply_tokens"] == 224
    assert a.PROFILES[2][2] in plan["guidance"]
    event = dict(hook_event_name="UserPromptSubmit", cwd=str(tmp_path), prompt="review a regression")
    hook = subprocess.check_output([sys.executable, "-IBS", "installer/lib/assistance.py",
                                    "--hook-root", str(tmp_path)], cwd=tmp_path/"StarLotus",
                                   input=json.dumps(event).encode())
    assert a.PROFILES[3][2] in json.loads(hook)["hookSpecificOutput"]["additionalContext"]


def test_cli_defaults_and_overrides():
    cli = [sys.executable, "-IBS", str(ROOT/"installer/lib/assistance.py")]
    assert b"--level-profile" not in subprocess.check_output(cli+["--help"])

    def preview(*flags):
        return json.loads(subprocess.check_output(cli+list(flags), input=b"coordinate changes"))

    default = preview()
    assert default == preview("--level", "auto") == preview("--skills", "--level-profile")
    assert default == preview("--level-profile")
    assert default["reply_tokens"] == 448 and default["automatic"]
    override = preview("--level", "5", "--reply", "700", "--reply-style", "off")
    assert override["reply_tokens"] == 700 and override["register"] is None
    reduced = preview("--window", "2495", "--used", "32")
    assert reduced["level"] == 4 and reduced["reply_tokens"] == 320
    assert reduced["guidance_limit"] == 1792 and a.PROFILES[3][2] in reduced["guidance"]
    assert preview("--client", "codex", "--reply-style", "document")["register"] == "document"
    assert preview("--level", "2")["reply_tokens"] == 160
    assert preview("--level", "1")["reply_tokens"] == 96
    for flags in (["--guides"], ["--probe", "--level-profile"], ["--code-index", "relative"]):
        result = subprocess.run(cli+flags, input=b"demo", capture_output=True)
        assert result.returncode == 2
