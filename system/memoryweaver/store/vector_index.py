"""Offline, opt-in CPU vector snapshots. The memory store retains all authority."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile

import faiss
import numpy as np


def _tokens(text):
    return re.findall(r"\w+", text.casefold())


def _visible(store, project, thread, include_inferred):
    rows = store.query_browse(project=project, confidence="all" if include_inferred else "explicit")
    records = {}
    for r in rows:
        if (r.revoked or r.superseded or r.provenance_status != "valid"
                or (r.confidence != "explicit" and not (include_inferred and r.confidence == "inferred"))
                or (project and r.project != project) or (thread and r.thread != thread)):
            continue
        if not r.identity_key or r.identity_key in records:
            raise ValueError("missing or duplicate memory identity")
        records[r.identity_key] = r
    return [records[k] for k in sorted(records)]


def _fingerprint(records, scope):
    digest = hashlib.sha256(json.dumps(scope).encode())
    for r in records:
        digest.update(json.dumps([r.identity_key, r.text, r.confidence, r.project, r.thread],
                                 ensure_ascii=False).encode())
    return digest.hexdigest()


def _matrix(texts, vocabulary, idf):
    matrix = np.zeros((len(texts), len(vocabulary)), dtype="float32")
    for row, text in zip(matrix, texts):
        for term, count in Counter(_tokens(text)).items():
            if term in vocabulary:
                row[vocabulary[term]] = np.log1p(count)
    matrix *= idf
    faiss.normalize_L2(matrix)
    return matrix


def fit(texts):
    """Fit bounded local TF-IDF/LSA once. No model downloads or query-time fitting."""
    df = Counter()
    for text in texts:
        df.update(set(_tokens(text)))
    words = sorted(df, key=lambda t: (-df[t], t))[:1024]
    if not words:
        raise ValueError("no indexable terms")
    vocabulary = {word: i for i, word in enumerate(words)}
    idf = np.array([1 + np.log((1 + len(texts)) / (1 + df[w])) for w in words], dtype="float32")

    def batches():
        for start in range(0, len(texts), 512):
            yield _matrix(texts[start:start + 512], vocabulary, idf)

    gram = np.zeros((len(words), len(words)), dtype="float64")
    for block in batches():
        gram += block.T @ block
    values, basis = np.linalg.eigh(gram)
    rank = min(64, max(1, len(words) // 2), int((values > values[-1] * 1e-7).sum()))
    projection = np.ascontiguousarray(basis[:, -rank:], dtype="float32")
    vectors = np.vstack([block @ projection for block in batches()])
    faiss.normalize_L2(vectors)
    return dict(words=np.array(words), idf=idf, projection=projection, vectors=vectors)


def train(vectors, trainer, clusters):
    """Use the same normalized rows for exact search and both IVF trainers."""
    n, d = vectors.shape
    if trainer == "none" and clusters == 0:
        return np.empty((0, d), dtype="float32")
    if not 2 <= clusters <= min(n // 4, 4096):
        raise ValueError("IVF requires 2..4096 clusters and at least four rows per cluster")
    if trainer == "emeans":
        from faiss.contrib.e_means import NumpyEmeans
        centers, _ = NumpyEmeans(d, clusters, spherical=True, seed=1234).train(vectors)
    elif trainer == "kmeans":
        km = faiss.Kmeans(d, clusters, niter=25, spherical=True, seed=1234)
        km.train(vectors)
        centers = km.centroids
    else:
        raise ValueError("choose kmeans or emeans for IVF")
    if not np.isfinite(centers).all():
        raise ValueError("invalid centroid")
    return centers


def make_index(vectors, centers, probes):
    d = vectors.shape[1]
    index = faiss.IndexFlatIP(d)
    if len(centers):
        if not 1 <= probes <= len(centers):
            raise ValueError("probes must be between 1 and the cluster count")
        index.add(centers)
        index = faiss.IndexIVFFlat(index, d, len(centers), faiss.METRIC_INNER_PRODUCT)
        index.nprobe = probes
    if not index.is_trained:
        raise ValueError("untrained index")
    index.add(vectors)
    return index


def build(store, directory, *, project=None, thread=None, include_inferred=False,
          trainer="none", clusters=0, probes=1):
    """Publish an immutable data-only snapshot. Never activate or replace one."""
    scope = (project, thread, include_inferred)
    rows = _visible(store, *scope)
    if not rows or len(rows) > 100_000 or sum(len(r.text) for r in rows) > 32_000_000:
        raise ValueError("select 1..100000 records and at most 32 million characters")
    data = fit([r.text for r in rows])
    centers = train(data["vectors"], trainer, clusters)
    make_index(data["vectors"], centers, probes)
    directory = Path(directory).resolve(strict=True)
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as f:
        temp = Path(f.name)
    try:
        with temp.open("wb") as f:
            np.savez(f, version=1, fingerprint=_fingerprint(rows, scope),
                     trainer=trainer, probes=probes, centers=centers, **data)
        target = directory / (hashlib.sha256(temp.read_bytes()).hexdigest() + ".npz")
        os.link(temp, target)
        return target
    finally:
        temp.unlink(missing_ok=True)


@lru_cache(maxsize=2)
def _load(path, stamp):
    # Only accept locally built, operator-owned files. No pickle or native index deserialization.
    payload = path.read_bytes()
    if path.name != hashlib.sha256(payload).hexdigest() + ".npz":
        raise ValueError("vector snapshot checksum mismatch")
    with np.load(io.BytesIO(payload), allow_pickle=False) as data:
        if int(data["version"]) != 1:
            raise ValueError("unknown vector snapshot version")
        words = {w: i for i, w in enumerate(data["words"].tolist())}
        projection, idf = data["projection"], data["idf"]
        index = make_index(data["vectors"], data["centers"], int(data["probes"]))
        return str(data["fingerprint"]), str(data["trainer"]), words, idf, projection, index


def search_store(store, text, top_k, project=None, thread=None, include_inferred=False):
    mode = os.environ.get("STARLOTUS_VECTOR_INDEX")
    trainer = os.environ.get("STARLOTUS_CLUSTER_TRAINER", "kmeans") if mode == "faiss-ivf" else "none"
    if mode not in ("faiss-flat", "faiss-ivf") or (mode == "faiss-ivf" and trainer not in ("kmeans", "emeans")):
        raise ValueError("invalid vector index or trainer")
    path = Path(os.environ.get("STARLOTUS_VECTOR_PATH", ""))
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise ValueError("set STARLOTUS_VECTOR_PATH to an absolute private snapshot file")
    stat = path.stat()
    fingerprint, method, words, idf, projection, index = _load(
        path, (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns))
    scope = (project, thread, include_inferred)
    rows = _visible(store, *scope)
    if method != trainer or index.ntotal != len(rows) or fingerprint != _fingerprint(rows, scope):
        raise ValueError("stale or mismatched vector snapshot, rebuild for this scope")
    query = _matrix([text], words, idf) @ projection
    if not np.any(query) or top_k < 1:
        return []
    faiss.normalize_L2(query)
    scores, positions = index.search(query, min(int(top_k), len(rows)))
    # Normalized float32 inner products can exceed one by a few ULPs.
    np.minimum(scores, 1.0, out=scores)
    return [{**rows[pos].to_chroma_doc(), "score": float(score), "distance": 1 - float(score),
             "retrieval_mode": mode, "trainer": trainer}
            for score, pos in zip(scores[0], positions[0]) if pos >= 0 and score > 1e-8]


def marm_ranker(store, project, *, thread=None, include_inferred=False):
    """Trusted host callback for MARM records mirrored from this store."""
    if not project:
        raise ValueError("MARM requires a project")

    def rank(question, active):
        allowed = {r["id"]: (r["text"], r["source"]) for r in active
                   if r.get("project") == project and r.get("state") == "active"
                   and r.get("kind") == "memory"}
        if not allowed:
            return []
        hits = search_store(store, question, 2000, project, thread, include_inferred)
        return [hit["id"] for hit in hits
                if allowed.get(hit["id"]) == (hit["document"], hit["metadata"]["source_uri"])]

    return rank


def main():
    from .chroma import ChromaDBAdapter
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--project")
    parser.add_argument("--thread")
    parser.add_argument("--include-inferred", action="store_true")
    parser.add_argument("--trainer", choices=["none", "kmeans", "emeans"], default="none")
    parser.add_argument("--clusters", type=int, default=0)
    parser.add_argument("--probes", type=int, default=1)
    parser.add_argument("--apply", action="store_true")
    options = vars(parser.parse_args())
    if not options.pop("apply"):
        print("Preview only. Add --apply to create a private snapshot. No activation.")
        return
    print(build(ChromaDBAdapter(), **options))


if __name__ == "__main__":
    main()
