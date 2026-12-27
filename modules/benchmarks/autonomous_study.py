"""Freeze complete paired trials and report outcomes without dropping losses."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
import random

ARMS = ("stock", "keyword", "bm25", "essentials", "dependency", "full")
MODELS = ("gpt-oss:120b-cloud", "glm-5.3-flash:cloud", "gemma4:31b-cloud")
LANGUAGES = ("Python", "JavaScript/TypeScript", "Rust", "Go", "C#")


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def freeze(rows, stage, models=MODELS, used=()):
    if stage not in ("pilot", "development", "holdout"):
        raise ValueError("unknown study stage")
    if not rows or not models or not set(models) <= set(MODELS) or len(set(models)) != len(models):
        raise ValueError("invalid cohort")
    ids = [r["fix"] for r in rows]
    if len(ids) != len(set(ids)) or set(ids).intersection(used):
        raise ValueError("duplicate or reused change")
    if len({r["inputs"] for r in rows}) != len(rows):
        raise ValueError("duplicate source snapshot")
    if stage != "pilot" and (len(rows) < (100 if stage == "development" else 300)
                             or set(models) != set(MODELS)):
        raise ValueError("undersized schedule")
    if stage == "holdout":
        if not used or {r["language"] for r in rows} != set(LANGUAGES):
            raise ValueError("require disjoint development history and all five languages")
        if any(not r.get("issue_url") or not r.get("opened_after_freeze") for r in rows):
            raise ValueError("fresh issue provenance required")
    rng = random.Random(827)
    schedule = []
    for row in rows:
        if ("fail" not in row["before"].values() or "pass" not in row["before"].values()
                or not row.get("reference") or not row.get("inputs")):
            raise ValueError("missing calibration")
        for model in models:
            arms = list(ARMS)
            rng.shuffle(arms)
            for arm in arms:
                schedule.append([row["fix"], model, arm])
    return dict(stage=stage, cohort=sha(rows), schedule=schedule, seed=827,
                calls=2, output_limit=1600, primary=["full", "keyword"],
                quality={"absolute": 0.10, "relative": 0.20, "invalid": 0.05,
                         "regression_margin": 0.02})


def paired(results, left, right):
    # Cluster seeds and models on the issue, preserving matched observations.
    units = collections.defaultdict(list)
    wins = losses = 0
    for (issue, model, arm), value in results.items():
        if arm != left:
            continue
        other = results[issue, model, right]
        diff = int(value["success"]) - int(other["success"])
        wins += diff > 0
        losses += diff < 0
        units[issue].append(diff)
    means = [sum(v)/len(v) for v in units.values()]
    rng = random.Random(827)
    boot = sorted(sum(rng.choices(means, k=len(means)))/len(means) for _ in range(5000))
    return dict(wins=wins, losses=losses, difference=sum(means)/len(means),
                interval95=[boot[125], boot[4874]] if len(means) >= 2 and len(set(means)) > 1 else None)


def report(plan, rows):
    expected = {tuple(k) for k in plan["schedule"]}
    results = {}
    for row in rows:
        key = tuple(row["key"])
        if key not in expected or key in results or row["plan"] != sha(plan):
            raise ValueError("foreign or duplicate attempt")
        if type(row["success"]) is not bool or (row["success"] and (
                row["status"] != "success" or row["regressions"] != 0 or not row.get("patch"))):
            raise ValueError("inconsistent acceptance")
        results[key] = row
    if len(results) != len(expected):
        return dict(complete=False, observed=len(results), missing=len(expected)-len(results))
    counts = {}
    for arm in ARMS:
        group = [v for k,v in results.items() if k[2] == arm]
        counts[arm] = dict(attempts=len(group), passed=sum(r["success"] for r in group),
                           regressions=sum(bool(r["regressions"]) for r in group),
                           unknown=sum(r["regressions"] is None for r in group),
                           statuses=dict(collections.Counter(r["status"] for r in group)),
                           tokens=sum(r["tokens"] for r in group), seconds=sum(r["seconds"] for r in group))
    return dict(complete=True, stage=plan["stage"], counts=counts,
                primary=paired(results, *plan["primary"]),
                controls={arm: paired(results, "full", arm) for arm in ARMS[:-1]},
                by_model={m:paired({k:v for k,v in results.items() if k[1] == m}, *plan["primary"])
                          for m in sorted({k[1] for k in results})})


def sample_size(discordance, gain=0.10):
    if not 0 < gain <= discordance <= 1:
        raise ValueError("invalid paired effect")
    return math.ceil(((1.96 * math.sqrt(discordance) +
                       0.842 * math.sqrt(discordance - gain**2)) / gain)**2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    plan = json.loads((args.run / "plan.json").read_text())
    print(json.dumps(report(plan, [json.loads(p.read_text()) for p in
                                    sorted((args.run / "results").glob("*.json"))]), indent=2))
