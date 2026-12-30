"""Check ordinary source decisions through the same interface as a coding host."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
saved = sys.path[:]
sys.path.insert(0, str(ROOT/"modules/marm"))
import workspace as ws
from index import build
sys.path[:] = saved


@pytest.fixture
def project(tmp_path):
    root = tmp_path.resolve()/"code"
    root.mkdir()
    (root/"items.py").write_text("def price_total(count):\n    return count * 3\n")
    (root/"test_items.py").write_text("def test_cart():\n    assert price_total(1) == 3\n")
    db = root.parent/"code.sqlite"
    assert ws.refresh(db, "Shop", root, ["test_items.py", "items.py"])["updated"] == 2
    return db, "Shop", root


def test_select_and_refresh(project):
    db, name, root = project
    src = root/"items.py"
    result = ws.lookup(*project, "fix price_total")
    first, second = result["evidence"]
    assert first["symbol"] == "price_total" and first["line"] == 1
    assert second["source"] == "test_items.py" and second["relation"] == "possible caller"
    assert first["sha256"] == ws.sha256(src.read_bytes()).hexdigest()
    assert result["evidence_bytes"] == len(ws.encoded(result["evidence"])) <= 4096
    assert ws.refresh(*project, ["items.py"])["updated"] == 0
    src.write_text("def price_total(count):\n    return count * 8\n")
    assert ws.lookup(*project, "fix price_total")["reason"] == "stale"
    assert ws.refresh(*project, ["items.py"]) == dict(files=2, updated=1, removed=0)
    assert "* 8" in ws.lookup(*project, "price total")["evidence"][0]["excerpt"]
    (root/"test_items.py").unlink()
    assert not ws.lookup(*project, "price total")["evidence"]
    ws.refresh(*project, [], ["test_items.py"])
    assert len(ws.lookup(*project, "price total")["evidence"]) == 1


def test_refuse_weak_or_inconsistent_sources(project):
    db, name, root = project
    for query in ("[no-context] price_total", "count", "please fix this", "unrelated problem"):
        assert not ws.lookup(*project, query)["evidence"]
    assert not ws.lookup(*project, "price_total", budget=4)["evidence"]
    with pytest.raises(ValueError):
        ws.lookup(db, name, root.parent, "price total")
    with pytest.raises(ValueError):
        ws.refresh(db, "Other", root, ["items.py"])
    with pytest.raises(ValueError):
        ws.refresh(*project, ["../other.py"])
    (root/"z.py").write_text("def invalid(")
    with pytest.raises(SyntaxError):
        ws.refresh(*project, ["z.py"], ["items.py"])
    assert ws.lookup(*project, "price total")["evidence"][0]["source"] == "items.py"


def test_real_hook_and_context(project):
    db, name, root = project
    notes = root.parent/"notes.sqlite"
    build(notes, name, [ROOT/"docs/QUICK-START.md"])
    cmd = [sys.executable, "-IB", str(ROOT/"modules/adapters/native_server.py"),
           "--database", str(notes), "--project", name, "--assist",
           "--code-index", str(db), "--source-root", str(root)]

    def request(data, *args):
        return json.loads(subprocess.check_output(cmd + list(args), input=json.dumps(data).encode()))

    text = "fix price_total"
    event = dict(hook_event_name="UserPromptSubmit", cwd=str(root), prompt=text)
    assert "items.py" in request(event, "--hook-root", str(root))["hookSpecificOutput"]["additionalContext"]
    assert request(event, "--hook-root", str(root.parent)) == {}
    assert request(dict(query=text), "--tool", "star_context") == ws.lookup(*project, text)
    (root/"items.py").unlink()
    assert request(event, "--hook-root", str(root)) == {}


def test_managed_connection_tracks_citations_and_rejects_drift(project):
    from shutil import copyfile
    from test_reader_refresh import rpc

    db, name, root = project
    kit = root.parent/"kit"
    notes = root.parent/"notes.db"
    build(notes, name, [ROOT/"docs/QUICK-START.md"])
    server = "modules/adapters/native_server.py"
    required = [server, "modules/worker-transport/worker_port/mcp.py"]
    required += ["modules/marm/"+n+".py" for n in
                 ("index", "context", "catalog", "activity", "marm", "workspace")]
    hashes = {}
    for item in required:
        (kit/item).parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT/item, kit/item)
        hashes[item] = ws.sha256((kit/item).read_bytes()).hexdigest()
    (kit/"managed-files.json").write_text(json.dumps(dict(
        install_root=str(kit), files=required, sha256=hashes)))
    cmd = [sys.executable, "-IB", str(kit/server), "--database", str(notes),
           "--project", name, "--assist", "--source-root", str(root), "--code-index", str(db)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        try:
            rpc(proc, "initialize", dict(protocolVersion="2025-06-18", capabilities={},
                                         clientInfo=dict(name="test", version="1")))
            rpc(proc, "notifications/initialized", {}, None)

            def ask(error=False):
                reply = rpc(proc, "tools/call", dict(name="star_context", arguments=dict(query="price_total")))
                assert reply["isError"] == error
                if not error:
                    return json.loads(reply["content"][0]["text"])

            assert "* 3" in ask()["evidence"][0]["excerpt"]
            (root/"items.py").write_text("def price_total(n): return n * 7\n")
            assert ask()["reason"] == "stale"
            ws.refresh(*project, ["items.py"])
            assert "* 7" in ask()["evidence"][0]["excerpt"]
            (kit/"modules/marm/workspace.py").write_text("raise RuntimeError\n")
            ask(error=True)
            assert proc.poll() is None
        finally:
            proc.stdin.close()
