"""Larger inputs, scope isolation, optional numerical backends and measured planning."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "system"), str(ROOT / "modules/marm"), str(ROOT / "modules/execution-efficiency")]
from memoryweaver.models import MemoryRecord
from memoryweaver.store.chroma import ChromaDBAdapter
from memoryweaver.store.fts import FTS5Adapter
from index import build, Index
from efficiency import measure


def test_quarantine_export_uses_selected_store(tmp_path, monkeypatch):
    from memoryweaver import m2_repair
    monkeypatch.setattr(m2_repair, "MW_DATA_DIR", tmp_path)
    path = m2_repair.export_bad_memories([])
    assert path.parent == tmp_path / "quarantine"
    assert json.loads(path.read_bytes())["count"] == 0


def test_large_index_and_long_chain(tmp_path):
    source = tmp_path / "edges.jsonl"
    def row(n):
        return dict(id=str(n), source="fixture", project="Fern", state="active", text="connection",
                    subject=str(n), object=str(n+1), predicate="uses", kind="link")
    source.write_text("\n".join(json.dumps(row(n)) for n in range(3000)))
    handbook = tmp_path / "manual.md"
    handbook.write_text("Cobalt widget instructions")
    db = tmp_path / "index.sqlite"
    assert build(db, "Fern", [source, handbook])["records"] == 3001
    index = Index(db, "Fern")
    assert index.search("cobalt")[0]["input"] == "manual.md"
    assert not index.search("absent")
    chain, = index.path_to("0", ["uses"]*8)
    assert [r["object"] for r in chain] == [str(i+1) for i in range(8)]
    assert not index.path_to("0", ["uses", "unknown"])
    with pytest.raises(ValueError):
        index.path_to("0", ["uses"]*13)
    with pytest.raises(ValueError):
        Index(db, "other").search("cobalt")
    with pytest.raises(ValueError):
        build(db, "Fern", [source])


def test_atomic_snapshot_rejects_duplicates_and_hidden_rows(tmp_path):
    file = tmp_path / "source.json"
    data = json.loads((ROOT / "modules/marm/example.json").read_bytes())
    db = tmp_path / "index"
    data["records"].append(data["records"][0])
    file.write_text(json.dumps(data))
    with pytest.raises(sqlite3.IntegrityError):
        build(db, "Fern", [file])
    assert not db.exists()
    data["records"].pop()
    for r in data["records"]:
        if r["id"] == "G2":
            r["revoked"] = True
    file.write_text(json.dumps(data))
    build(db, "Fern", [file])
    assert not Index(db, "Fern").path_to("Fern", ["uses", "owned_by"])


def memory(tmp_path, monkeypatch, engine):
    monkeypatch.setenv("MEMORYWEAVER_FTS_DB_PATH", str(tmp_path / "fts.db"))
    store = ChromaDBAdapter(tmp_path / "store", embedding=engine)
    for n, text in enumerate(["engine sedan", "engine car", "peach fruit", "apple fruit", "private sedan"]):
        store.upsert(MemoryRecord(text=text, source_uri=f"fixture://{n}", memory_type="decision",
                     confidence="explicit", project="other" if n == 4 else "Fern",
                     timestamp=datetime.now(timezone.utc)))
    FTS5Adapter().sync_from_chroma(store)
    return store


def test_hybrid_does_not_reintroduce_other_projects(tmp_path, monkeypatch):
    store = memory(tmp_path, monkeypatch, "lexical")
    assert not store.query_hybrid("private", project="Fern")
    assert len(store.query_semantic("sedan", project="Fern")) == 1


def test_optional_lsa_recovers_nonoverlapping_text(tmp_path, monkeypatch):
    pytest.importorskip("numpy")
    store = memory(tmp_path, monkeypatch, "lsa")
    matches = store.query_semantic("sedan", project="Fern")
    assert store.last_search == "lsa"
    assert {r["document"] for r in matches} == {"engine sedan", "engine car"}
    assert not store.query_semantic("unseen", project="Fern")
    from memoryweaver.commands import recall
    monkeypatch.setattr(recall, "SQLiteMemoryStore",
                        lambda embedding: ChromaDBAdapter(tmp_path / "store", embedding=embedding))
    args = ["sedan", "--project", "Fern", "--decay", "off", "--search"]
    semantic = recall.run([*args, "semantic"])
    lexical = recall.run([*args, "lexical"])
    assert "lsa" in semantic and "engine car" in semantic and "private sedan" not in semantic
    assert "lexical" in lexical and "engine car" not in lexical


def test_actual_token_count_and_refusal():
    if not os.environ.get("STARLOTUS_TEST_TOKENIZER"):
        pytest.skip("opt in after caching the tokenizer vocabulary")
    codec = pytest.importorskip("tiktoken").get_encoding("o200k_base")
    sample = dict(window=24, reply=10, items=[
        dict(id="policy", required=True, priority=1, text="Always keep this."),
        dict(id="notes", required=False, priority=2, text="notes " * 80)])
    result = measure(sample, "o200k_base", 3)
    data = result["measurement"]
    assert data["included"] == len(codec.encode_ordinary("Always keep this."))
    assert data["before"] == data["included"] + data["deferred"]
    assert result["include"] == ["policy"] and data["runs"] == 3
    with pytest.raises(ValueError):
        measure(dict(sample, window=11), "o200k_base")
    with pytest.raises(ValueError):
        measure(dict(sample, items=[dict(sample["items"][0], tokens=1)]), "o200k_base")
