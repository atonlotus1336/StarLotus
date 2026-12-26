"""Audit observed before/after test receipts. No execution of submitted commands."""
import argparse
import json
from pathlib import Path
import re

ARMS = ("source", "keyword", "behavior")


def require(value, reason):
    if not value:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate field or test ID")
    return obj


def baseline(receipt):
    require(isinstance(receipt, dict) and set(receipt) == {"suite", "checks"}, "invalid receipt")
    require(isinstance(receipt["suite"], str) and re.fullmatch("[0-9a-f]{64}", receipt["suite"]),
            "expected SHA256 of frozen tests")
    checks = receipt["checks"]
    require(isinstance(checks, dict) and checks and
            all(isinstance(k, str) and k.strip() and v in ("pass", "fail") for k, v in checks.items()),
            "missing, skipped or errored checks")
    return {k for k, v in checks.items() if v == "fail"}


def verify(before, after):
    """All prior failures must turn green. Preserve every passing check."""
    failed = baseline(before)
    require(failed and len(failed) < len(before["checks"]), "need a failure and a passing control")
    remaining = baseline(after)
    require(before["suite"] == after["suite"] and before["checks"].keys() == after["checks"].keys(),
            "test suite or check IDs changed")
    return dict(accepted=not remaining, fixed=sorted(failed - remaining),
                unresolved=sorted(remaining & failed), regressions=sorted(remaining - failed))


def compare(rows):
    """Each issue has a single baseline. Retain missing proposals as unverified."""
    require(isinstance(rows, list) and rows, "no trials")
    seen = set()
    result = {k: dict.fromkeys(ARMS, 0) for k in ("passed", "unverified", "regressing_edits")}
    for arm in ARMS[:2]:
        result["vs_" + arm] = dict(gained=[], lost=[], tied=0)
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"issue", "model", "base", "before", "arms"},
                "invalid trial fields")
        issue = row["issue"]
        require(isinstance(issue, str) and issue.strip() and issue not in seen, "duplicate or missing issue")
        seen.add(issue)
        require(isinstance(row["base"], str) and re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", row["base"]),
                "expected base digest")
        require(isinstance(row["model"], str) and row["model"].strip() and row["model"] == rows[0]["model"],
                "provide one fixed model per comparison")
        require(isinstance(row["arms"], dict) and set(row["arms"]) == set(ARMS), "missing condition")
        before = row["before"]
        verify(before, before)
        accepted = {}
        for arm in ARMS:
            after = row["arms"][arm]
            if after is None:
                result["unverified"][arm] += 1
                accepted[arm] = False
                continue
            score = verify(before, after)
            accepted[arm] = score["accepted"]
            result["passed"][arm] += score["accepted"]
            result["regressing_edits"][arm] += bool(score["regressions"])
        for arm in ARMS[:2]:
            delta = result["vs_" + arm]
            if accepted[arm] == accepted["behavior"]:
                delta["tied"] += 1
            else:
                delta["gained" if accepted["behavior"] else "lost"].append(issue)
    return dict(issues=len(rows), model=rows[0]["model"], **result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report", type=Path, help="UTF-8 JSON with before/after receipts or paired trials")
    args = cli.parse_args()
    try:
        data = json.loads(args.report.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        if isinstance(data, list):
            outcome = compare(data)
        else:
            require(isinstance(data, dict) and set(data) == {"before", "after"}, "expected before and after")
            outcome = verify(data["before"], data["after"])
        print(json.dumps(outcome, indent=2))
        if outcome.get("accepted") is False:
            raise SystemExit(1)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
