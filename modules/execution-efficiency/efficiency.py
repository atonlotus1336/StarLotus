"""Plan one context window from host measurements. No provider calls."""
import argparse
import json
import time
from statistics import median
from pathlib import Path


def count(n):
    if type(n) is not int or not 0 <= n <= 10**9:
        raise ValueError("Expected a nonnegative integer token count")
    return n


def plan(request):
    if set(request) != {"window", "reply", "items"} or type(request["items"]) is not list:
        raise ValueError("Supply window, reply and items")
    window, reserve = count(request["window"]), count(request["reply"])
    if not reserve:
        raise ValueError("Reserve room for a response")
    seen, keep, omit, optional = set(), [], [], []
    left = window - reserve
    for row in request["items"]:
        if set(row) != {"id", "tokens", "required", "priority"}:
            raise ValueError("Check the item fields")
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in seen or type(row["required"]) is not bool:
            raise ValueError("Use unique IDs and boolean required flags")
        seen.add(key)
        size = count(row["tokens"])
        rank = count(row["priority"])
        if row["required"]:
            keep.append(key)
            left -= size
        else:
            optional.append((rank, key, size))
    if left < 0:
        raise ValueError("Required context and reply do not fit. Split the task.")
    for _, key, size in sorted(optional, key=lambda row: -row[0]):
        if size <= left:
            keep.append(key)
            left -= size
        else:
            omit.append(key)
    return {"include": keep, "defer": omit, "reply": reserve, "remaining": left}


def measure(request, encoding, repeats=1):
    """Tokenize actual item bodies, never trust a competing caller estimate."""
    if encoding not in {"o200k_base", "cl100k_base"} or type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("unsupported encoding or benchmark length")
    import tiktoken
    codec = tiktoken.get_encoding(encoding)
    items = request["items"]
    if (not isinstance(items, list) or len(items) > 4096
            or any(not isinstance(r, dict) or set(r) != {"id", "text", "priority", "required"}
                   or not isinstance(r["text"], str) for r in items)
            or sum(len(r["text"].encode()) for r in items) > 4_000_000):
        raise ValueError("expected up to 4096 text items and 4 MB of input")
    samples = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        rows = []
        for item in items:
            row = dict(item)
            row["tokens"] = len(codec.encode_ordinary(row.pop("text")))
            rows.append(row)
        result = plan(dict(request, items=rows))
        samples.append(time.perf_counter_ns() - start)
    counts = {r["id"]: r["tokens"] for r in rows}
    result["measurement"] = dict(encoding=encoding, item_tokens=counts,
                                 before=sum(counts.values()),
                                 included=sum(counts[k] for k in result["include"]),
                                 deferred=sum(counts[k] for k in result["defer"]),
                                 runs=repeats, median_ns=median(samples), min_ns=min(samples),
                                 provider_calls=0)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--encoding", choices=["o200k_base", "cl100k_base"])
    parser.add_argument("--benchmark", type=int)
    args = parser.parse_args()
    if args.self_test:
        data = dict(window=100, reply=20, items=[
            dict(id="policy", tokens=50, required=True, priority=0),
            dict(id="notes", tokens=40, required=False, priority=1),
            dict(id="source", tokens=30, required=False, priority=2)])
        assert plan(data)["defer"] == ["notes"]
        try:
            plan(dict(data, window=60))
        except ValueError:
            print("PASS oversized required input refused")
            return
        raise AssertionError("Required policy was dropped")
    if not args.request:
        parser.error("Supply a request or --self-test")
    try:
        request = json.loads(args.request.read_text(encoding="utf-8-sig"))
        if args.benchmark is not None and not args.encoding:
            parser.error("--benchmark requires --encoding")
        print(json.dumps(measure(request, args.encoding, args.benchmark if args.benchmark is not None else 1)
                         if args.encoding else plan(request)))
    except (ValueError, OSError, TypeError, KeyError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
