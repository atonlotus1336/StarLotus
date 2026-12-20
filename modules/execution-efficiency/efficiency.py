"""Plan one context window from host measurements. No provider calls."""
import argparse
import json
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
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
        print(json.dumps(plan(json.loads(args.request.read_text(encoding="utf-8-sig")))))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
