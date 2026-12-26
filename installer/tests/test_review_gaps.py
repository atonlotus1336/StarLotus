"""Exercise each reference bridge with an actual stdio server, separate from live host checks."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from threading import Timer

import pytest

ROOT = Path(__file__).resolve().parents[2]
MODULES = ROOT / "modules"
sys.path[:0] = [str(ROOT), str(ROOT / "system"), *(str(MODULES / name) for name in
                 ("performance-runtime", "adapter-sdk", "orchestration-core", "marm"))]
from installer.lib.native import HOSTS
from starlotus_adapter import HarnessManifest, UniversalHarnessBridge
from starlotus_core import OrchestrationCore
from index import build


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "fern.db"
    build(path, "Fern", [MODULES / "marm/example.json"])
    return path


@pytest.mark.parametrize("host", HOSTS)
def test_reference_bridge_invokes_real_search(host, database):
    folder = MODULES / "adapters" / host
    manifest = HarnessManifest.load(folder / "harness-manifest.json",
                                    catalog_path=MODULES / "orchestration-protocol/operation-catalog.json")
    adapter = runpy.run_path(str(folder / manifest.adapter_entrypoint))[manifest.adapter_class](manifest)
    event = runpy.run_path(str(folder / "conformance_driver.py"))["make_event"]
    core = OrchestrationCore.for_project(database, "Fern")
    try:
        bridge = UniversalHarnessBridge(manifest=manifest, adapter=adapter, core=core)
        with pytest.raises(ValueError):
            adapter.initialize("recipient://wrong/config", manifest.data_reference)
        assert adapter.readiness_signal()["status"] == "inactive"
        bridge.initialize(session_id="review")
        assert adapter.readiness_signal() == dict(status="translation-ready", host_verified=False, provider_calls=0)
        def send(op, **payload):
            return bridge.dispatch(event(op, dict(payload, approval_reference="host"), "review", "active"))
        args = dict(tool_id="star_search", arguments={"query": "spreadsheets"})
        assert send("tool.invoke", **args).envelope["kind"] == "error"
        connected = send("mcp.connect", server_id="project", config_reference="local-index")
        assert connected.envelope["payload"]["state"] == "probed"
        response = send("tool.invoke", **args)
        row = response.envelope["payload"]["result"][0]
        assert row["id"] == "D-17" and row["sha256"] in json.dumps(response.local_response)
        assert row["sha256"] == hashlib.sha256((MODULES / "marm/example.json").read_bytes()).hexdigest()
        bridge.shutdown(session_id="review", reason="finished")
        assert adapter.readiness_signal()["status"] == "inactive"
    finally:
        core.close()


def test_complete_draft_rejects_api_drift_without_running_code(tmp_path):
    session = runpy.run_path(str(MODULES / "performance-runtime/runtime.py"))["Session"]
    project = tmp_path / "code"
    project.mkdir()
    src = project / "maths.py"
    src.write_bytes(b"def plus(x, y): return x-y\n")
    original = src.read_bytes()
    policy = tmp_path / "policy.json"
    rules = dict(file=src.name, required=[], forbidden=[], validators={"functions": {"plus": ["x", "y"]}})
    policy.write_text(json.dumps(rules))
    draft = dict(file=src.name, sha256=hashlib.sha256(original).hexdigest(),
                 content='"""Add two numbers."""\ndef plus(x, y):\n    return x + y\n')
    with session(project, policy) as worker:
        bad = dict(draft, content="def plus(a, b): return a+b")
        assert worker.check([bad])["status"] == "rejected"
        result = worker.check([bad, draft])
        assert result["status"] == "verified" and result["selected"] == 1
        assert worker.check([dict(draft, content="def plus(x, y)")])["status"] == "rejected"
        assert worker.check([draft, dict(draft, before="x")])["status"] == "blocked"
        assert src.read_bytes() == original
    policy.write_text(json.dumps(dict(rules, validators={}, required=["plus"])))
    with session(project, policy) as worker:
        assert worker.check([draft])["status"] == "rejected"


def test_recall_names_real_ranker(tmp_path, monkeypatch):
    from memoryweaver.commands import recall
    from memoryweaver.store.chroma import SQLiteMemoryStore, ChromaDBAdapter
    assert SQLiteMemoryStore is ChromaDBAdapter
    monkeypatch.setattr(recall, "SQLiteMemoryStore", lambda embedding: SQLiteMemoryStore(tmp_path, embedding=embedding))
    assert "lexical" in recall.run(["query", "--search", "lexical"])
    monkeypatch.setitem(sys.modules, "numpy", None)
    assert "LSA unavailable" in recall.run(["query", "--search", "semantic"])


def test_memory_status_distinguishes_live_and_retired(tmp_path):
    from datetime import datetime, timezone
    from memoryweaver.models import MemoryRecord
    from memoryweaver.store.chroma import SQLiteMemoryStore
    store = SQLiteMemoryStore(tmp_path / "chroma")
    for text in ("kept", "removed"):
        record = MemoryRecord(text=text, source_uri="fixture://" + text, memory_type="decision",
                              confidence="explicit", timestamp=datetime.now(timezone.utc), project="Fern")
        store.upsert(record)
    store.delete_soft(record.identity_key, revoked=True)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "system"), MEMORYWEAVER_DATA_DIR=str(tmp_path),
               MEMORYWEAVER_FTS_DB_PATH=str(tmp_path / "fts.db"), STARLOTUS_EMBEDDING="lexical")
    result = subprocess.check_output([sys.executable, "-B", "-S", "-m", "memoryweaver", "status"],
                                     cwd=tmp_path, env=env, text=True, timeout=30)
    assert "SQLite" in result and "1 live / 2 total" in result and "tombstones" in result


def test_fts_releases_connections(tmp_path, monkeypatch):
    import sqlite3
    from memoryweaver.store.fts import FTS5Adapter
    opened = []
    connect = FTS5Adapter._connect
    def track(self):
        db = connect(self)
        opened.append(db)
        return db
    monkeypatch.setattr(FTS5Adapter, "_connect", track)
    index = FTS5Adapter(tmp_path / "index.db")
    from memoryweaver.store.chroma import SQLiteMemoryStore
    index.sync_from_chroma(SQLiteMemoryStore(tmp_path / "memory"))
    assert index.count() == 0 and index.search("missing") == []
    assert len(opened) == 4
    for db in opened:
        with pytest.raises(sqlite3.ProgrammingError):
            db.execute("SELECT 1")


def test_mcp_semantic_recall_while_stdin_remains_open(tmp_path):
    pytest.importorskip("mcp.server")
    pytest.importorskip("numpy")
    from datetime import datetime, timezone
    from memoryweaver.models import MemoryRecord
    from memoryweaver.store.chroma import SQLiteMemoryStore
    store = SQLiteMemoryStore(tmp_path / "chroma")
    for text in ("engine car", "engine sedan", "fruit apple", "fruit peach", "revoked sedan"):
        record = MemoryRecord(text=text, source_uri="fixture://" + text, memory_type="decision",
                              confidence="explicit", timestamp=datetime.now(timezone.utc), project="Fern")
        store.upsert(record)
    store.delete_soft(record.identity_key, revoked=True)
    env = dict(os.environ, MEMORYWEAVER_DATA_DIR=str(tmp_path), MEMORYWEAVER_SOURCE_DIR=str(ROOT / "system"),
               MEMORYWEAVER_FTS_DB_PATH=str(tmp_path / "fts.db"), STARLOTUS_EMBEDDING="lexical")
    with subprocess.Popen([sys.executable, "-B", str(ROOT / "system/memoryweaver-mcp/server.py")],
                          cwd=tmp_path, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        timer = Timer(45, proc.kill)
        timer.start()
        try:
            def send(method, params, key=None):
                request = dict(jsonrpc="2.0", method=method, params=params)
                if key is not None:
                    request["id"] = key
                proc.stdin.write(json.dumps(request).encode() + b"\n")
                proc.stdin.flush()
                if key is not None:
                    raw = proc.stdout.readline()
                    assert raw, "no MCP reply while stdin remained open"
                    reply = json.loads(raw)
                    assert reply["id"] == key and not reply["result"].get("isError")
                    return reply["result"]
            send("initialize", dict(protocolVersion="2025-06-18", capabilities={},
                                    clientInfo=dict(name="review", version="1")), 1)
            send("notifications/initialized", {})
            status = send("tools/call", dict(name="memory_status", arguments={}), 2)
            assert "4 live / 5 total" in status["content"][0]["text"]
            for key, mode in enumerate(("lexical", "semantic"), 3):
                args = dict(query="sedan", project="Fern", search=mode)
                result = send("tools/call", dict(name="memory_recall", arguments=args), key)
                text = result["content"][0]["text"]
                assert "engine sedan" in text and "revoked sedan" not in text
                assert ("engine car" in text) == (mode == "semantic")
            proc.stdin.close()
            assert proc.wait(timeout=10) == 0
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()


def test_installed_connect_uses_target_and_restores_bytes(tmp_path, database):
    def kit(*args, success=True):
        proc = subprocess.run([sys.executable, "-B", "installer/kit.py", *args], cwd=ROOT,
                              capture_output=True, timeout=180)
        assert proc.returncode == (0 if success else 2), (proc.stdout, proc.stderr)
        return json.loads(proc.stdout)
    target, state = tmp_path / "installed kit", tmp_path / "rollback"
    state.mkdir(mode=0o700)
    config = tmp_path / "config.toml"
    original = b'# preserved\n'
    config.write_bytes(original)
    yes = ["--apply", "--yes"]
    kit("install", "--target", target, "--data-dir", tmp_path / "data", *yes)
    base = ["connect", "--target", target, "--harness", "codex", "--config", config, "--state", state]
    project = ["--database", database, "--project", "Fern"]
    kit(*base, *project, *yes, success=False)
    assert kit(*base, "--native", "attach", *project)["status"] == "DRY-RUN"
    kit(*base, "--native", "attach", "--database", database, "--project", "Wrong", *yes, success=False)
    assert config.read_bytes() == original and not list(state.iterdir())
    receipt = kit(*base, "--native", "attach", *project, *yes)["checks"][0]
    assert receipt["server_probe"] == "passed" and not receipt["host_verified"]
    import tomllib
    args = tomllib.loads(config.read_text())["mcp_servers"]["starlotus"]["args"]
    script = target / "modules/adapters/native_server.py"
    assert str(script.resolve()) in args
    forwarded = subprocess.check_output([sys.executable, "-B", "installer/integrate.py", *base,
                                         "--native", "probe", *project], cwd=ROOT, timeout=90)
    assert json.loads(forwarded)["checks"][0]["server_probe"] == "passed"
    assert kit(*base, "--native", "probe", *project)["checks"][0]["changed"] is False
    script.write_bytes(b"raise RuntimeError('drift')\n")
    kit(*base, "--native", "probe", *project, success=False)
    kit(*base, "--native", "detach", *yes)
    assert config.read_bytes() == original and not list(state.iterdir())
