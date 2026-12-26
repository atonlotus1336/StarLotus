"""Provider-free checks for the optional DeepSeek Harness search probe."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools/dsh/verify.py"
COMMAND = [sys.executable, "-I", "-S", "-B", str(TOOL)]
SOURCE = ROOT / "modules/marm/example.json"
HIT = {"id": "D-17", "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest()}
ANSWER = " ".join(HIT.values())


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.setattr(sys, "path", sys.path.copy())
    for module in ("native_server", "index", "mcp", "marm"):
        monkeypatch.delitem(sys.modules, module, raising=False)
    try:
        yield runpy.run_path(str(TOOL))
    finally:
        for module in ("native_server", "index", "mcp", "marm"):
            sys.modules.pop(module, None)


def test_real_stdio_offline(tmp_path):
    result = subprocess.run(COMMAND, cwd=tmp_path, capture_output=True, check=True, timeout=20)
    assert json.loads(result.stdout) == {"mode": "offline", "attempts": ["pass"], "citation": HIT}
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("events,reply,expected", [
    ([], ANSWER, "no_call"),
    ([HIT], ANSWER[:-1], "wrong_citation"),
    ([HIT], "BLOCKED " + ANSWER, "wrong_citation"),
    ([HIT, HIT], ANSWER, "unexpected_call"),
    ([None], ANSWER, "unexpected_call"),
    ([dict(HIT, id="other")], ANSWER, "unexpected_call"),
    ([HIT], ANSWER + "\n", "pass"),
])
def test_acceptance(probe, events, reply, expected):
    assert probe["verdict"](events, reply, HIT) == expected


@pytest.mark.parametrize("status", ["pass", "launcher_error", "wrong_citation",
                                    "unexpected_call", "sign_in_required", "no_call"])
def test_retry_only_on_miss(probe, tmp_path, status):
    calls = []

    def execute(folder, *args):
        calls.append(folder.name)
        return status

    for retry in (False, True):
        calls.clear()
        result = probe["run"](tmp_path, "runtime", "trial", retry, {}, HIT, execute)
        twice = retry and status == "no_call"
        assert calls == (["first", "second"] if twice else ["first"])
        assert result == [status] * len(calls)


def test_real_index_and_rejections(probe, tmp_path):
    database = tmp_path / "sample.db"
    probe["build"](database, "Fern", [SOURCE])
    before = database.read_bytes()
    args = COMMAND + ["--database", str(database), "--project", "Fern", "--query", "spreadsheets"]
    result = subprocess.run(args, capture_output=True, check=True, timeout=20)
    assert json.loads(result.stdout)["citation"] == HIT
    for project, query in [("Other", "spreadsheets"), ("Fern", "absentwordxyz"), ("Fern", "a\nb")]:
        with pytest.raises(ValueError):
            probe["prepare"](tmp_path, database, project, query)
    server = probe["TrialServer"](database, "Fern")
    server.query = "spreadsheets"
    assert server.invoke("star_search", {"query": server.query}) == [HIT]
    with pytest.raises(ValueError):
        server.invoke("star_search", {"query": "other"})
    assert database.read_bytes() == before


def test_unrecognized_plugin_refused():
    if not shutil.which("node"):
        pytest.skip("optional Node runtime unavailable")
    result = subprocess.run(["node", "--input-type=module", "-e",
                             "import {adapt} from './launch.mjs'; adapt('changed');"],
                            cwd=TOOL.parent, capture_output=True, timeout=15)
    assert result.returncode != 0 and b"Unrecognized MCP plugin" in result.stderr
