"""Recalculate the Click pilot or the larger paired studies without running patches."""
import argparse
import base64
import json
import random
import re
from collections import Counter
from pathlib import Path

ARMS = ("stock", "keyword", "essentials", "level3")
TARGETS = {"fallback": ["variadic", "short", "long", "default"], "csv": ["csv", "bounded"]}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(data):
    require(data["cases"] == TARGETS, "unexpected tasks")
    checks = data["regressions"]
    require(len(set(checks)) == len(checks) == 9, "missing regression checks")
    baseline = {test: False for tests in TARGETS.values() for test in tests}
    require(not set(checks).intersection(baseline), "overlapping checks")
    baseline.update(dict.fromkeys(checks, True))
    require(data["base"] == baseline, "baseline drift")
    schedule = [[task, arm] for task, order in zip(TARGETS, [ARMS, ARMS[::-1]]) for arm in order]
    rows = data["trials"]
    require(data["contract"]["schedule"] == schedule and
            [[row["task"], row["arm"]] for row in rows] == schedule, "incomplete or reordered pairs")
    totals = {arm: Counter() for arm in ARMS}
    for row in rows:
        for field in ("input", "output", "reads", "calls"):
            require(type(row[field]) is int and row[field] >= 0, "invalid counts")
        require(row["input"] > 0 and row["calls"] == 1 + int(row["reads"] > 0), "missing usage")
        require(re.fullmatch("[0-9a-f]{64}", row["proposed_sha256"]), "missing proposal hash")
        outcome = row["outcome"]
        passed = row["targets"]
        broken = row["regressions"]
        if outcome in {"invalid", "test_error"}:
            require(passed is None and broken is None, "invented test result")
        else:
            count = len(TARGETS[row["task"]])
            require(type(passed) is int and 0 <= passed <= count, "invalid target count")
            require(type(broken) is list and set(broken) <= set(checks)
                    and len(set(broken)) == len(broken), "unknown regression")
            require(outcome == ("passed" if passed == count and not broken else "failed"),
                    "unsupported verdict")
        totals[row["arm"]].update(attempts=1, passed=int(outcome == "passed"),
                                  invalid=int(outcome == "invalid"), errors=int(outcome == "test_error"),
                                  scored=int(broken is not None), regressions=len(broken or []),
                                  used_tool=int(row["reads"] > 0), input=row["input"], output=row["output"])
    return totals


STUDY_ARMS = {"stock": "Stock", "keyword": "Keyword", "guard": "Guard only",
              "essentials": "Essentials", "level3": "Essentials plus Level 3"}
SEEDS = (417, 823, 1637)
UNSCORED = {"nonunique_or_missing_anchor", "no_submission", "syntax_error",
            "unchanged", "invalid_edits", "runner_restriction"}


def study(data, group):
    """Validate one fixed cohort and render the rows used in the public tables."""
    cases = data[group]["issues"]
    size = 30 if group == "primary" else 5
    require(len(cases) == len({case["base"] for case in cases.values()}) == size,
            "missing or repeated issue")
    expected = {(key, seed, arm) for key in cases for seed in SEEDS for arm in STUDY_ARMS}
    scores, receipts, controls = {}, set(), {}
    spoiled = {arm: [] for arm in STUDY_ARMS}
    totals = {arm: Counter() for arm in STUDY_ARMS}
    for values in data[group]["attempts"]:
        row = dict(zip(data["columns"], values, strict=True))
        key, seed, arm = row["issue"], row["seed"], row["arm"]
        pair = key, seed, arm
        require(pair in expected and pair not in scores, "invalid or duplicate pairing")
        receipt = base64.b64decode(row["receipt_sha256_base64"], validate=True)
        require(len(receipt) == 32 and receipt not in receipts,
                "missing or reused receipt")
        receipts.add(receipt)
        for field in ("calls", "files_changed", "lookup_requested", "lookup_hit",
                      "input_tokens", "output_tokens"):
            require(type(row[field]) is int and row[field] >= 0, "invalid usage")
        require(1 <= row["calls"] <= 3 and row["input_tokens"] > 0 and
                row["lookup_hit"] <= row["lookup_requested"], "inconsistent calls")
        status = row["status"]
        tests, regressions = row["target_passes"], row["regressions"]
        tested = status in {"pass", "failed_tests"}
        if tested:
            case = cases[key]
            require(type(tests) is int and 0 <= tests <= case["targets"] and
                    type(regressions) is int and 0 <= regressions <= case["controls"]
                    and row["files_changed"] > 0, "invalid test result")
            require((status == "pass") == (tests == case["targets"] and not regressions),
                    "unsupported verdict")
        else:
            require(status in UNSCORED and tests is None and regressions is None,
                    "invented test result")
        if tested and tests == cases[key]["targets"] and regressions:
            spoiled[arm].append(dict(issue=key, seed=seed, controls_broken=regressions))
        scores[pair] = int(status == "pass")
        controls[pair] = ("broken" if regressions else "clean") if tested else "unknown"
        totals[arm].update(passed=scores[pair], tested=int(tested),
                           regressions=int(bool(regressions)), lookup=int(row["lookup_requested"] > 0),
                           inputs=row["input_tokens"], outputs=row["output_tokens"])
    require(scores.keys() == expected, "missing attempts")
    lines = []
    for arm, label in STUDY_ARMS.items():
        t = totals[arm]
        count = size * len(SEEDS)
        solved = sum(any(scores[k, s, arm] for s in SEEDS) for k in cases)
        lines.append(f"| {label} | {t['passed']}/{count} | {solved}/{size} | "
                     f"{t['regressions']}/{t['tested']} | {t['lookup']}/{count} | "
                     f"{t['inputs']:,} | {t['outputs']:,} |")
    differences = [[scores[k, s, "essentials"] - scores[k, s, "keyword"]
                    for s in SEEDS] for k in cases]
    pairs = Counter(v for issue in differences for v in issue)
    result = {"table": lines, "wins": pairs[1], "losses": pairs[-1], "ties": pairs[0]}
    result["target_complete"] = {
        arm: dict(total=totals[arm]["passed"] + len(spoiled[arm]), clean=totals[arm]["passed"],
                  lost_to_regressions=spoiled[arm])
        for arm in STUDY_ARMS
    }
    # Matching on issue and seed avoids counting an untested submission as clean.
    grid = Counter((controls[k, s, "stock"], controls[k, s, "guard"])
                   for k in cases for s in SEEDS)
    states = ("clean", "broken", "unknown")
    result["stock_rows_guard_columns"] = {
        left: {right: grid[left, right] for right in states} for left in states
    }
    result["guard_only_breaks"] = {
        k: [s for s in SEEDS if controls[k, s, "stock"] == "clean"
            and controls[k, s, "guard"] == "broken"] for k in cases
        if any(controls[k, s, "stock"] == "clean" and controls[k, s, "guard"] == "broken"
               for s in SEEDS)
    }
    if group == "primary":
        # Resample issues as units to keep all seeds of a given issue together.
        rng = random.Random(905)
        values = list(map(sum, differences))
        samples = sorted(sum(rng.choices(values, k=size)) for _ in range(10000))
        result["interval_pp"] = [round(100 * samples[i] / (size * len(SEEDS)), 2)
                                 for i in (249, 9749)]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", action="store_true", help="audit the 450 and 75 attempt cohorts")
    args = parser.parse_args()
    if args.study:
        data = json.loads(Path(__file__).with_name("issue_runs.json").read_bytes())
        for group in ("primary", "multi"):
            result = study(data, group)
            print(group, *result.pop("table"), json.dumps(result), sep="\n")
    else:
        print(json.dumps(audit(json.loads(Path(__file__).with_name("click-pilot.json").read_bytes())), indent=2))
