"""Score historical file localization without running or importing third-party code."""

import argparse
import collections
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = {
    "click": "fb0a8e1a6283e5267478120a6cc0a01909fff3b0",
    "packaging": "219904a1428b96bf7031d11738dc45b42c241b2b",
    "pytest": "b252dc21da10c669486b2ace7b052a6b049b7e4b",
}
ORIGINAL = 30
HOLDOUT = 10


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args], timeout=90)


def terms(x):
    return re.findall("[a-z0-9]+", x.lower())


def cases(repo, pin):
    raw = git(
        repo,
        "log",
        "--first-parent",
        "-n",
        "300",
        "--format=%x1e%H%x1f%P%x1f%s%x1f%b%x1d",
        "--no-renames",
        "--diff-merges=first-parent",
        "--name-status",
        pin,
    )
    for item in raw.decode("utf8", errors="replace").split("\x1e")[1:]:
        head, changes = item.split("\x1d", 1)
        rev, parents, title, body = head.split("\x1f", 3)
        if not parents:
            continue
        if title.lower().startswith("merge pull request"):
            if not body.strip():
                continue
            title = body.strip().splitlines()[0]
        if re.search(
            r"\b(?:security|CVE|vulnerab\w*|malicious|exploit|attack|crypto\w*|dependencies|dependabot|release|bump)\b",
            title,
            re.I,
        ):
            continue
        keys = terms(re.sub(r"#\d+", "", title))
        if not 3 <= len(keys) <= 32:
            continue
        changed = sorted(
            line[2:]
            for line in changes.splitlines()
            if line.startswith("M\tsrc/") and line.endswith(".py")
        )
        if changed:
            yield rev, parents.split()[0], " ".join(keys), changed


def snapshot(repo, base, cache):
    paths = {}
    for line in git(repo, "ls-tree", "-r", base, "--", "src/").decode().splitlines():
        info, name = line.split("\t", 1)
        mode, typ, oid = info.split()
        if not name.endswith(".py") or not mode.startswith("100"):
            continue
        paths[name] = oid
    needed = sorted(set(paths.values()) - cache.keys())
    if needed:
        raw = subprocess.check_output(
            ["git", "-C", str(repo), "cat-file", "--batch"],
            input="".join(k + "\n" for k in needed).encode(),
        )
        pos = 0
        for oid in needed:
            end = raw.index(b"\n", pos)
            key, typ, size = raw[pos:end].decode().split()
            assert key == oid and typ == "blob"
            data = raw[end + 1 : end + 1 + int(size)]
            cache[oid] = " ".join(terms(data.decode("utf8", errors="replace")))
            pos = end + int(size) + 2
        assert pos == len(raw)
    return {name: " ".join(terms(name)) + " " + cache[oid] for name, oid in paths.items()}, sha(
        json.dumps(paths, sort_keys=True).encode()
    )


def rank(docs, query):
    q = set(query.split())
    score = {k: len(q.intersection(text.split())) for k, text in docs.items()}
    keyword = sorted((k for k in docs if score[k]), key=lambda k: (-score[k], k))[:5]
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "search.db"
        src = Path(temp) / "notes.jsonl"
        rows = [
            dict(
                id="f" + str(i).zfill(4),
                source=k,
                kind="document",
                text=v,
                project="Review",
                state="active",
            )
            for i, (k, v) in enumerate(sorted(docs.items()))
        ]
        src.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf8", newline="\n")
        build(db, "Review", [src])
        hits = Index(db, "Review").search(query, limit=5)
        kit = [h["source"] for h in hits]
        assert all(docs[h["source"]][:800] == h["excerpt"] for h in hits)
    return keyword, kit


def rarity(docs, query):
    # Secondary control: weight each shared term once by inverse file frequency.
    q = set(query.split())
    hits = {k: sorted(q.intersection(text.split())) for k, text in docs.items()}
    df = collections.Counter(t for words in hits.values() for t in words)
    weights = {t: math.log((1 + len(docs)) / (1 + n)) for t, n in df.items()}
    score = {k: sum(weights[t] for t in words) for k, words in hits.items() if words}
    return sorted(score, key=lambda k: (-score[k], k))[:5]


def summarize(rows):
    summary = {}
    for k in (1, 3, 5):

        def hits(method):
            return {row["commit"] for row in rows if set(row["changed"]) & set(row[method][:k])}

        kit, keyword, weighted = map(hits, ("kit", "keyword", "rarity"))
        summary[k] = dict(
            kit=len(kit),
            keyword=len(keyword),
            weighted=len(weighted),
            wins=len(kit - keyword),
            losses=len(keyword - kit),
            weighted_wins=len(kit - weighted),
            weighted_losses=len(weighted - kit),
        )
    return summary


def evaluate(root, extended=False):
    buckets = {"original": [], "holdout": []}
    limit = ORIGINAL + HOLDOUT
    if extended:
        buckets["extension"] = []
        limit += 40
    for name, pin in PIN.items():
        repo = root / ("history-" + name + ".git")
        cache = {}
        seen = set()
        for rev, base, query, changed in cases(repo, pin):
            docs, tree = snapshot(repo, base, cache)
            if rev in seen or not set(changed) <= docs.keys() or rev == base:
                raise ValueError("invalid parent or duplicate change")
            keyword, kit = rank(docs, query)
            row = dict(
                repo=name,
                commit=rev,
                parent=base,
                source_map=tree,
                query=query,
                candidates=len(docs),
                changed=changed,
                keyword=keyword,
                kit=kit,
                rarity=rarity(docs, query),
            )
            cohort = "original" if len(seen) < ORIGINAL else "holdout"
            if len(seen) >= ORIGINAL + HOLDOUT:
                cohort = "extension"
            buckets[cohort].append(row)
            seen.add(rev)
            if len(seen) == limit:
                break
        if len(seen) != limit:
            raise ValueError("insufficient history for " + name)
    return buckets


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repos", type=Path, help="parent of the three pinned local Git mirrors")
    parser.add_argument("--save", type=Path, help="optional new file for per-change rankings")
    parser.add_argument("--extended", action="store_true", help="score the next 40 eligible changes per project")
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "marm"))
    from index import Index, build

    result = evaluate(args.repos.resolve(), args.extended)
    for cohort, rows in result.items():
        for name in PIN:
            subset = [r for r in rows if r["repo"] == name]
            print(cohort, name, len(subset), summarize(subset)[3])
        print(cohort, "all", len(rows), summarize(rows))
        print("Ranking digest", sha(json.dumps(rows, sort_keys=True).encode()))
    if args.save:
        with args.save.open("x", encoding="utf8", newline="\n") as stream:
            json.dump(result, stream, indent=2)
