"""Optional local latent semantic analysis, fitted only to the caller's visible records."""
from collections import Counter
import re


def lsa_scores(text, documents, dimensions=32):
    """Project log-scaled TF-IDF into a low-rank space, then compare by cosine."""
    return lsa_batch_scores([text], documents, dimensions)[0]


def lsa_batch_scores(queries, documents, dimensions=32):
    """Fit once per visible corpus. Query terms never influence the fit."""
    if len(queries) > 256:
        raise ValueError("split the query batch")
    if not queries:
        return []
    if not documents:
        return [[] for _ in queries]
    if len(documents) > 1024 or sum(map(len, documents)) > 4_000_000:
        raise ValueError("narrow the project for the local LSA backend")
    if type(dimensions) is not int or not 1 <= dimensions <= 256:
        raise ValueError("invalid latent dimension")
    import numpy as np

    def terms(value):
        return Counter(re.findall(r"\w+", value.casefold()))
    rows = [terms(doc) for doc in documents]
    df = Counter(word for row in rows for word in row)
    vocabulary = sorted(df, key=lambda term: (-df[term], term))[:4096]
    if not vocabulary:
        return [[0.0] * len(rows) for _ in queries]
    idf = 1 + np.log((len(rows)+1) / (1 + np.array([df[w] for w in vocabulary])))
    def vector(row):
        raw = np.log1p([row[w] for w in vocabulary]) * idf
        return raw / max(float(np.linalg.norm(raw)), 1e-12)
    matrix = np.stack([vector(row) for row in rows])
    _, values, basis = np.linalg.svd(matrix, full_matrices=False)
    rank = min(dimensions, max(1, len(values)//2), int(np.sum(values > 1e-9)))
    projection = basis[:rank].T
    latent = matrix @ projection
    query = np.stack([vector(terms(text)) for text in queries]) @ projection
    scale = np.outer(np.linalg.norm(query, axis=1), np.linalg.norm(latent, axis=1))
    scores = np.divide(query @ latent.T, scale, out=np.zeros_like(scale), where=scale > 1e-10)
    return np.clip(scores, 0, 1).tolist()
