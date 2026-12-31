"""Use synthetic data and a private temporary snapshot only."""
from datetime import datetime, timezone
import os
import subprocess
import sys
from pathlib import Path

import pytest

from memoryweaver.models import MemoryRecord
from memoryweaver.store.chroma import ChromaDBAdapter


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for name in ("VECTOR_INDEX", "VECTOR_PATH", "CLUSTER_TRAINER", "EMBEDDING"):
        monkeypatch.delenv("STARLOTUS_" + name, raising=False)


def test_disabled_imports_no_faiss(tmp_path):
    root = Path(__file__).resolve().parents[1]
    command = """
import sys
from memoryweaver.store.chroma import ChromaDBAdapter
store = ChromaDBAdapter(persist_dir=sys.argv[1])
assert store.embedding == 'lexical'
assert store.query_semantic('test') == []
assert 'faiss' not in sys.modules
"""
    subprocess.run([sys.executable, "-B", "-c", command, str(tmp_path)], cwd=root,
                   env=dict(os.environ, MEMORYWEAVER_DATA_DIR=str(tmp_path)), check=True)


def record(i, project="Demo", **kwargs):
    return MemoryRecord(text=f"topic{i % 12} symbol{i} source docs {i % 7}",
                        source_uri=f"note{i}", memory_type="decision",
                        confidence=kwargs.pop("confidence", "explicit"), project=project,
                        timestamp=datetime.now(timezone.utc), **kwargs)


@pytest.fixture
def sample(tmp_path, monkeypatch):
    faiss = pytest.importorskip("faiss")
    from memoryweaver.store import vector_index as mod
    threads = faiss.omp_get_max_threads()
    faiss.omp_set_num_threads(1)
    store = ChromaDBAdapter(persist_dir=tmp_path / "db")
    rows = [record(i) for i in range(180)]
    for row in rows + [record(200, project="Other"), record(201, confidence="inferred"),
                       record(202, revoked=True), record(203, superseded=True),
                       record(204, provenance_status="quarantined")]:
        store.upsert(row)

    def configure(trainer="none", **kwargs):
        path = mod.build(store, tmp_path, project="Demo", trainer=trainer,
                         clusters=0 if trainer == "none" else 4, **kwargs)
        monkeypatch.setenv("STARLOTUS_VECTOR_PATH", str(path))
        monkeypatch.setenv("STARLOTUS_VECTOR_INDEX", "faiss-flat" if trainer == "none" else "faiss-ivf")
        if trainer != "none":
            monkeypatch.setenv("STARLOTUS_CLUSTER_TRAINER", trainer)
        return ChromaDBAdapter(persist_dir=tmp_path / "db"), path

    try:
        yield configure, rows, mod
    finally:
        mod._load.cache_clear()
        faiss.omp_set_num_threads(threads)


@pytest.mark.parametrize("trainer", ["none", "kmeans", "emeans"])
def test_vector_search(sample, trainer, monkeypatch):
    configure, rows, mod = sample
    store, path = configure(trainer, probes=1 if trainer == "none" else 4)
    monkeypatch.setattr(mod, "train", lambda *args: pytest.fail("query trained clusters"))
    result = store.query_semantic(rows[4].text, project="Demo")
    assert result[0]["id"] == rows[4].identity_key
    assert result[0]["trainer"] == trainer
    assert {r["id"] for r in result} <= {r.identity_key for r in rows}
    assert store.query_semantic("novocabulary", project="Demo") == []
    for filters in (dict(project="Other"), dict(project="Demo", thread="wrong"),
                    dict(project="Demo", include_inferred=True)):
        with pytest.raises(ValueError, match="mismatched"):
            store.query_semantic("source", **filters)
    path.write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="checksum"):
        store.query_semantic("source", project="Demo")


def test_cosine_roundoff_cannot_produce_negative_distance(sample, monkeypatch):
    configure, rows, mod = sample
    store, _ = configure()
    original = mod._load

    class RoundedIndex:
        ntotal = len(rows)

        def search(self, query, limit):
            # One float32 step above 1, as seen for identical normalized inputs.
            return mod.np.array([[1.0000001192092896]], dtype="float32"), mod.np.array([[0]])

    with monkeypatch.context() as patch:
        patch.setattr(mod, "_load", lambda *args: (*original(*args)[:-1], RoundedIndex()))
        hit = store.query_semantic(rows[0].text, project="Demo", top_k=1)[0]
    assert (hit["score"], hit["distance"]) == (1.0, 0.0)


def test_stale_and_disabled_trainer(sample, monkeypatch):
    configure, rows, _ = sample
    store, path = configure("emeans")
    monkeypatch.delenv("STARLOTUS_CLUSTER_TRAINER")
    with pytest.raises(ValueError, match="mismatched"):
        store.query_semantic("topic1", project="Demo")
    monkeypatch.setenv("STARLOTUS_CLUSTER_TRAINER", "emeans")
    store.delete_soft(rows[0].identity_key, revoked=True)
    with pytest.raises(ValueError, match="stale"):
        store.query_hybrid("topic1", project="Demo")


def test_reject_invalid_build(sample, tmp_path):
    configure, _, mod = sample
    store, path = configure()
    with pytest.raises(ValueError, match="clusters"):
        mod.build(store, tmp_path, project="Demo", trainer="emeans", clusters=100)
    with pytest.raises(ValueError, match="probes"):
        mod.build(store, tmp_path, project="Demo", trainer="kmeans", clusters=4, probes=5)
    assert list(tmp_path.glob("*.npz")) == [path]


def test_marm_ranker_requires_matching_active_source(sample):
    configure, rows, mod = sample
    store, _ = configure()
    rank = mod.marm_ranker(store, "Demo")
    row = rows[4]
    memory = dict(id=row.identity_key, text=row.text, source=row.source_uri,
                  project="Demo", state="active", kind="memory")
    assert rank(row.text, [memory]) == [row.identity_key]
    for override in (dict(source="other"), dict(text="changed"), dict(state="revoked"),
                     dict(project="Other"), dict(kind="document")):
        assert rank(row.text, [dict(memory, **override)]) == []
