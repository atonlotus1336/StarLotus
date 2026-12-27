"""Local model output is data, never a command."""
import json
from pathlib import Path
import runpy

import pytest

TOOLS = runpy.run_path(str(Path(__file__).resolve().parents[2] / "modules/marm/tool_calls.py"))
parse = TOOLS["parse"]


def response(value, name="star_search", count=1):
    call = {"type": "function", "function": {"name": name, "arguments": value}}
    return {"message": {"role": "assistant", "tool_calls": [call] * count}}


def test_ollama_and_string_arguments():
    args = {"query": "spreadsheets"}
    expected = {"name": "star_search", "arguments": args}
    assert parse(json.dumps(response(args))) == expected
    assert parse(json.dumps({"choices": [response(json.dumps(args))]})) == expected
    assert parse(json.dumps(response({}, count=0))) is None
    assert parse('{"message":{"role":"assistant","content":"star_search()"}}') is None


@pytest.mark.parametrize("invalid", [
    response("not json"), response('{"query":"one","query":"two"}'),
    response({"query": ""}), response({"query": " "}), response({"query": "q" * 513}),
    response({"query": 8}), response({"query": "x", "database": "other"}),
    response({"query": "..."}), response({"query": " ".join(map(str, range(33)))}),
    response({"query": "x"}, name="other"), response({"query": "x"}, count=2),
    {"message": {"role": "user"}}, {"choices": []}, {"message": [], "choices": []},
    dict(response({"query": "x"}), done=False),
    {"choices": [dict(response({"query": "x"}), finish_reason="length")]},
])
def test_invalid_proposals(invalid):
    with pytest.raises(ValueError):
        parse(json.dumps(invalid))

def test_local_probe_only_records_proposals(monkeypatch, tmp_path):
    calls = []

    class Loopback:
        def __init__(self, host, port, timeout):
            assert (host, port, timeout) == ("127.0.0.1", 11434, 120)

        def request(self, method, path, body, headers):
            self.path = path
            if body:
                calls.append(json.loads(body))

        def getresponse(self):
            self.status = 200
            return self

        def read(self, limit):
            if self.path == "/api/tags":
                return b'{"models":[{"name":"fixture","digest":"local"}]}'
            if self.path == "/api/version":
                return b'{"version":"test"}'
            assert self.path == "/api/chat"
            return json.dumps(response({"query": "D-17"})).encode()

        def close(self):
            pass

    monkeypatch.setattr(TOOLS["http"].client, "HTTPConnection", Loopback)
    log = tmp_path / "capture.jsonl"
    totals = TOOLS["probe"]("fixture", log, scoped=True)
    assert totals == {"project": {"search": 8}, "general": {"search": 8}}
    assert len(calls) == 16 and all(len(c["messages"]) == 1 for c in calls)
    assert all("Fern" in c["tools"][0]["function"]["description"] for c in calls)
    assert len(log.read_bytes().splitlines()) == 17
    with pytest.raises(FileExistsError):
        TOOLS["probe"]("fixture", log)
