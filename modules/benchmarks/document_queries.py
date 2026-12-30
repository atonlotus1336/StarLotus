"""Compare guide retrieval against the fixed-window FTS5 search from 7739b3b."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/marm"))
from index import Index, build, document_chunks
from catalog import decision
from context import MAX_BYTES, encoded

LABELS = Path(__file__).with_suffix(".json")


def legacy(db, files):
    db.execute("CREATE VIRTUAL TABLE words USING fts5(id UNINDEXED,content)")
    for path in files:
        text = path.read_bytes().decode("utf-8-sig")
        for start in range(0, len(text), 2000):
            body = text[start:start+2000].strip()
            if body:
                key = f"{path.name}#{start}"
                db.execute("INSERT INTO words VALUES(?,?)", (key.casefold(), key + " " + body))


def previous(db, query):
    words = dict.fromkeys(re.findall(r"\w+", query))
    expression = " OR ".join('"' + w + '"' for w in words)
    return [key.split("#")[0] for key, in db.execute(
        "SELECT id FROM words WHERE words MATCH ? ORDER BY rank,id LIMIT 10", (expression,))]


def rank(names, expected):
    return next((i for i, name in enumerate(names, 1) if name.casefold() == expected.casefold()), 0)


def metrics(values):
    return {"top1": values.count(1), "top3": sum(0 < v <= 3 for v in values),
            "mrr10": round(sum(1/v for v in values if v) / len(values), 4)}


def questions():
    labels = json.loads(LABELS.read_bytes())
    cases = [(key, q) for key, queries in labels.items() for q in queries]
    if len(cases) < 100 or len({" ".join(q.casefold().split()) for _, q in cases}) != len(cases):
        raise ValueError("expected at least 100 unique questions")
    if any(not re.fullmatch(r"[A-Z0-9-]+\.md", name) for name in labels):
        raise ValueError("expected a local guide name")
    return labels, cases


def snapshot_scores(database, project):
    """Return only public question labels and ranks. Never export private hits."""
    labels, cases = questions()
    index = Index(database, project)
    with closing(index.open()) as db:
        present = {row[0] for row in db.execute("SELECT DISTINCT origin FROM docs")}
        if not set(labels) <= present:
            raise ValueError("snapshot lacks one or more benchmark guides")
    scores = []
    for expected, q in cases:
        hits = index.search(q, 10)
        current = rank([hit["input"] for hit in hits], expected)
        scores.append(dict(question=q, expected=expected, current=current))
    return dict(questions=len(cases), guides=len(labels), current=metrics([s["current"] for s in scores]),
                scores=scores)


def evaluate():
    labels, cases = questions()
    files = [ROOT / "docs" / key for key in sorted(labels)]
    scores = []
    sources = {p.name: p.read_bytes() for p in files}
    texts = {k: v.decode("utf-8-sig") for k, v in sources.items()}
    passages = {(name, offset): chunk for name, text in texts.items()
                for offset, chunk in document_chunks(text, ".md")}
    counts = dict(search_hits=0, over_800=0, context_hits=0, same_top_five=0)
    with tempfile.TemporaryDirectory() as tmp, closing(sqlite3.connect(":memory:")) as db:
        legacy(db, files)
        database = Path(tmp) / "guides.db"
        build(database, "Guides", files)
        index = Index(database, "Guides")
        for expected, q in cases:
            old = rank(previous(db, q), expected)
            hits = index.search(q, 10)
            compact = index.ranked(q)
            counts["same_top_five"] += [h["id"] for h, _ in compact] == [h["id"] for h in hits[:5]]
            context = decision(index, q)
            evidence = context["evidence"]
            if not context["evidence_bytes"] == len(encoded(evidence)) <= MAX_BYTES:
                raise ValueError("context budget mismatch")
            counts["context_hits"] += len(evidence)
            for hit in hits[:5] + evidence:
                name = hit["source"]
                start = hit.get("excerpt_offset", hit["offset"])
                if (hit["sha256"] != hashlib.sha256(sources[name]).hexdigest()
                        or not texts[name].startswith(hit["excerpt"], start)):
                    raise ValueError("inconsistent source citation")
            for hit in hits[:5]:
                if hit["excerpt"] != passages[hit["source"], hit["offset"]]:
                    raise ValueError("incomplete passage")
                counts["search_hits"] += 1
                counts["over_800"] += len(hit["excerpt"]) > 800
            new = rank([r["source"] for r in hits], expected)
            scores.append(dict(question=q, expected=expected, previous=old, current=new))
    inputs = hashlib.sha256()
    for path in [LABELS, *files]:
        inputs.update(path.name.encode())
        inputs.update(hashlib.sha256(path.read_bytes()).digest())
    return dict(questions=len(cases), guides=len(files), inputs=inputs.hexdigest(),
                passages=counts,
                previous=metrics([r["previous"] for r in scores]),
                current=metrics([r["current"] for r in scores]),
                gained=sum(r["current"] == 1 != r["previous"] for r in scores),
                lost=sum(r["previous"] == 1 != r["current"] for r in scores), scores=scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--snapshot", type=Path, help="Score an existing mixed index read-only")
    parser.add_argument("--project", help="Expected project of the supplied snapshot")
    args = parser.parse_args()
    if bool(args.snapshot) != bool(args.project):
        parser.error("supply --snapshot and --project together")
    result = snapshot_scores(args.snapshot, args.project) if args.snapshot else evaluate()
    if not args.details:
        del result["scores"]
    print(json.dumps(result, indent=2))
