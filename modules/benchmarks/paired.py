"""Audit an operator-supplied paired trial ledger. Never opens projects or contacts a model."""
import argparse
import json
from pathlib import Path
import re

ARMS = ("stock", "keyword", "kit")
MATCH = ("repo", "issue", "base", "model", "tests", "permissions", "seconds_limit", "token_limit")
FIELDS = {*MATCH, "arm", "order", "profile", "status", "regressions", "tool_calls",
          "seconds", "review_seconds", "tokens", "evidence"}
STATUSES = {"pass", "fail", "timeout", "setup_failed"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(rows):
    groups, seen = {}, set()
    for row in rows:
        require(type(row) is dict and set(row) == FIELDS, "wrong fields")
        for k in ("repo", "issue", "base", "model", "tests", "permissions", "profile", "evidence"):
            require(type(row[k]) is str and row[k].strip(), f"missing {k}")
        for k in ("tokens", "seconds", "review_seconds", "regressions", "tool_calls",
                  "order", "token_limit", "seconds_limit"):
            require(type(row[k]) is int and row[k] >= 0, f"invalid {k}")
        for k in ("base", "tests", "evidence"):
            require(re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", row[k]), "expected full digest")
        require(row["token_limit"] and row["seconds_limit"], "zero budget")
        require(row["profile"] not in seen, "reused profile")
        seen.add(row["profile"])
        arm = row["arm"]
        require(arm in ARMS and row["status"] in STATUSES, "unknown arm or status")
        group = groups.setdefault((row["repo"], row["issue"]), {})
        require(arm not in group, "duplicate trial")
        group[arm] = row
    require(groups, "empty trial")
    result = {a: dict(passed=0, failures=0, over_budget=0, tokens=0, seconds=0,
                      review_seconds=0, tool_calls=0, regressions=0) for a in ARMS}
    pairs = {"won": 0, "tied": 0, "lost": 0}
    for i, group in enumerate(groups.values()):
        require(set(group) == set(ARMS), "missing arm, record setup failures too")
        good = {}
        for j, arm in enumerate(ARMS):
            r = group[arm]
            require(all(r[k] == group["stock"][k] for k in MATCH), "unmatched conditions")
            require(r["order"] == (j - i) % 3 + 1, "order must rotate across issues")
            over = r["seconds"] > r["seconds_limit"] or r["tokens"] > r["token_limit"]
            good[arm] = r["status"] == "pass" and not over and not r["regressions"]
            totals = result[arm]
            totals["passed"] += good[arm]
            totals["failures"] += not good[arm]
            totals["over_budget"] += over
            for key in ("tokens", "seconds", "review_seconds", "tool_calls", "regressions"):
                totals[key] += r[key]
        pairs["tied" if good["kit"] == good["stock"] else "won" if good["kit"] else "lost"] += 1
    return dict(issues=len(groups), arms=result, kit_vs_stock=pairs)


def template():
    return [dict(repo="sample", issue="demo", base="a"*40, model="model-version",
                 tests="b"*64, permissions="local-edit", seconds_limit=600, token_limit=8000,
                 arm=a, order=j+1, profile="sample-"+a, status="setup_failed", regressions=0,
                 tool_calls=0, seconds=0, tokens=0, review_seconds=0, evidence=str(j)*64)
            for j, a in enumerate(ARMS)]


def selftest():
    rows = template()
    rows[2]["status"] = "pass"
    require(audit(rows)["kit_vs_stock"]["won"] == 1, "expected a win")
    for bad in ([], rows[:-1], rows + rows, [*rows[:-1], dict(rows[-1], model="other")],
                [*rows[:-1], dict(rows[-1], seconds=-1)], [*rows[:-1], dict(rows[-1], order=2)]):
        try:
            audit(bad)
        except ValueError:
            continue
        raise AssertionError("invalid trial admitted")
    for change in (dict(tokens=9000), dict(regressions=1), dict(status="timeout")):
        require(not audit([*rows[:-1], dict(rows[-1], **change)])["arms"]["kit"]["passed"],
                "failed trial counted as a pass")
    print("PASS")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--selftest", action="store_true")
    action.add_argument("--template", action="store_true")
    action.add_argument("--audit", type=Path)
    args = cli.parse_args()
    if args.selftest:
        selftest()
    elif args.template:
        for row in template():
            print(json.dumps(row))
    else:
        print(json.dumps(audit([json.loads(line) for line in
                                args.audit.read_text(encoding="utf-8-sig").splitlines()]), indent=2))
