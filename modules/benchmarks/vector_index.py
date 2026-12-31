"""Reproducible CPU microbenchmark. No memory store, embeddings API or network."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

import faiss
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "system"))
from memoryweaver.store.vector_index import fit, train, make_index


def benchmark(size, clusters, probes, include_emeans):
    rng = np.random.default_rng(1234)
    docs = [" ".join(f"word{i}" for i in row) for row in rng.integers(0, 512, (size, 24))]
    start = perf_counter()
    data = fit(docs)
    fit_ms = (perf_counter() - start) * 1000
    vectors = data["vectors"]
    # Perturb held-back vectors so the exact nearest neighbours are the reference.
    queries = vectors[-100:].copy()
    vectors = vectors[:-100]
    queries += rng.normal(0, .01, queries.shape).astype("float32")
    faiss.normalize_L2(queries)
    if include_emeans:
        from faiss.contrib import e_means  # Exclude the optional import from training time.
    results = []
    baseline = None
    for trainer in ["none", "kmeans"] + (["emeans"] if include_emeans else []):
        timings = []
        for _ in range(3):
            start = perf_counter()
            centers = train(vectors, trainer, clusters if trainer != "none" else 0)
            trained = perf_counter()
            index = make_index(vectors, centers, probes)
            ready = perf_counter()
            _, ids = index.search(queries, 10)
            end = perf_counter()
            timings.append((trained - start, ready - trained, end - ready))
        train_ms, add_ms, batch_ms = np.median(timings, axis=0) * 1000
        if baseline is None:
            baseline = ids
        hits = sum(len(set(a) & set(b)) for a, b in zip(baseline, ids))
        results.append(dict(trainer=trainer, train_ms=round(float(train_ms), 3),
                            add_ms=round(float(add_ms), 3),
                            batch_ms=round(float(batch_ms), 3),
                            index_bytes=len(faiss.serialize_index(index)),
                            recall_at_10=hits / baseline.size))
    return dict(faiss=faiss.__version__, threads=1, repeats=3, fit_ms=round(fit_ms, 3),
                indexed=len(vectors), queries=len(queries), clusters=clusters,
                probes=probes, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=4100)
    parser.add_argument("--clusters", type=int, default=32)
    parser.add_argument("--probes", type=int, default=8)
    parser.add_argument("--include-emeans", action="store_true")
    args = parser.parse_args()
    if not 256 <= args.rows <= 100000:
        parser.error("choose 256..100000 rows")
    faiss.omp_set_num_threads(1)
    print(json.dumps(benchmark(args.rows, args.clusters, args.probes, args.include_emeans), indent=2))
