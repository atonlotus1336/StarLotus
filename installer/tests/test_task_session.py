import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib import assistance, level_runtime, task_session


@pytest.fixture(autouse=True)
def settings(tmp_path, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path/"packs.json"))
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(tmp_path/"reply.json"))


def command(*args):
    return [sys.executable, "-IBS", assistance.__file__, "--skills", "--stream", *args]


def test_packet_and_scope():
    payload = [b'{"task":"x","client":"other"}', b'{"task":"x","level":"4"}', b'{"task":"x","used":true}',
               b'{"task":"x","task":"y"}', b'{"task":" [no-context] skip"}', b'\xff', b'{"task":"x"}']
    run = subprocess.run(command("--level", "1"), input=b"\n".join(payload), capture_output=True, check=True)
    rows = list(map(json.loads, run.stdout.splitlines()))
    assert [v["status"] for v in rows] == ["invalid"]*4 + ["disabled", "invalid", "ok"]
    assert rows[-1]["plan"]["level"] == 1
    for text, count in [(b"{}\n"*129, 128), (b"x"*65537+b"\n{}\n", 1)]:
        assert subprocess.check_output(command(), input=text).splitlines() == [b'{"status": "invalid"}']*count


def test_plan_cache_isolation():
    opts = SimpleNamespace(level="auto", window=4096, reply=None, used=0, assessment=None, model=None)
    session = task_session.Session()

    def plan(task="find the caller", **kwargs):
        return assistance.prepare(task, opts, session=session, **kwargs)

    original = plan()
    original["selected"].clear()
    assert plan()["selected"] and session.hits == 1
    opts.project_modes = [{"marm": "off"}]
    assert plan()["lookup"] == "disabled" and session.hits == 0
    assert plan(count=lambda value: len(value)) and session.hits == 0
    for i in range(22):
        plan("test " + str(i))
    assert len(session._plans) == 16


def test_recheck_sources(tmp_path):
    root = tmp_path/"project"
    root.mkdir()
    src = root/"price.py"
    src.write_bytes(b"def price(cost):\n    return cost + 1\n")
    db = tmp_path/"source.db"
    refresh = [sys.executable, "-IBS", ROOT/"modules/marm/workspace.py", db, "Demo", root, "refresh", src.name]
    assert json.loads(subprocess.check_output(refresh))["updated"] == 1
    assert json.loads(subprocess.check_output(refresh))["updated"] == 0
    args = command("--source-root", root, "--code-index", db, "--index-project", "Demo")
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def ask():
            proc.stdin.write(b'{"task":"find price"}\n')
            proc.stdin.flush()
            return json.loads(proc.stdout.readline())

        try:
            assert ask()["plan"]["lookup"] == "matched"
            assert ask()["timing"]["hits"] == 1
            src.write_bytes(b"def price(cost):\n    return cost - 3\n")
            stale = ask()["plan"]
            assert stale["lookup"] == "stale" and "cost + 1" not in stale["guidance"]
            assert json.loads(subprocess.check_output(refresh))["updated"] == 1
            assert "cost - 3" in ask()["plan"]["guidance"]
        finally:
            proc.stdin.close()
        assert proc.wait(timeout=10) == 0


def test_repeated_draft_rechecks_controls(tmp_path, monkeypatch):
    src = tmp_path/"price.py"
    src.write_bytes(b"price = 0\n")
    policy = [{"file": src.name, "validators": {"python": {}}}]
    patch = dict(file=src.name, sha256=hashlib.sha256(src.read_bytes()).hexdigest(), content="price = 1\n")
    registry = level_runtime._module("change-tools/validators").DEFAULT
    validate = registry.validate
    calls, controls = [], []

    def check(data, rules):
        calls.append(data)
        return validate(data, rules)

    monkeypatch.setattr(registry, "validate", check)
    result = level_runtime.review(tmp_path, policy, lambda _: [patch], level=4,
                                  controls=lambda x: controls.append(x) or "regression")
    assert result["proposal"] is None and len(calls) == 1 and len(controls) == 2
