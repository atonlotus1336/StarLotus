"""Recompute the historical Python comparisons offline from categorical outcomes."""
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from autonomous_study import paired

FILE = HERE / "repair_outcomes.csv"
DIGEST = "de892da67c01d984244c4314e0aef5a6d45ad044475a8d340bb1ee6f3d60cbb4"
MODELS = ("gpt-oss", "glm", "gemma")
ARMS = {"initial": ("stock", "keyword", "bm25", "essentials", "dependency", "full"),
        "rerun": ("keyword", "essentials", "revised"), "followup": ("retry",)}
GRADED = {"success", "regression", "unsolved"}
PROPOSALS = {"invalid", "restricted", "unchanged", "parsed"}
HEADER = ["study", "issue", "model", "policy", "status", "first", "second"]


def parse(text):
    reader = csv.reader(io.StringIO(text), strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("unexpected columns")
    expected = {(stage, str(i), model, arm) for stage, arms in ARMS.items()
                for i in range(1, 101) for model in MODELS for arm in arms}
    rows = {}
    for stage, issue, model, arm, status, first, second in reader:
        key = stage, issue, model, arm
        if key not in expected:
            raise ValueError("duplicate or unexpected trial")
        expected.remove(key)
        followup = stage == "followup"
        if first == "not_evaluated":
            valid = followup and second == "unused" and status == "no_control"
        elif first not in PROPOSALS or (second not in PROPOSALS and not (
                followup and second == "unused" and first == "parsed")):
            valid = False
        elif "parsed" not in (first, second):
            valid = status == second
        else:
            valid = (status in GRADED or status == "unscored" or
                     (status == "withheld" and arm in {"retry", "revised"}) or
                     (status == "no_control" and arm == "revised"))
        if not valid:
            raise ValueError("inconsistent outcome")
        rows[key] = (status, first, second)
    if expected:
        raise ValueError("missing trial")
    return rows


def summarize(text):
    rows = parse(text)
    totals = {}
    for stage, arms in ARMS.items():
        for arm in arms:
            group = {k:v for k,v in rows.items() if k[0] == stage and k[3] == arm}
            outcomes = Counter(v[0] for v in group.values())
            calls = Counter(c for v in group.values() for c in v[1:])
            winners = [k for k,v in group.items() if v[0] == "success"]
            totals[stage+"/"+arm] = dict(
                attempts=len(group), passed=len(winners), issues=len({k[1] for k in winners}),
                by_model={model:sum(k[2] == model for k in winners) for model in MODELS},
                graded=sum(outcomes[x] for x in GRADED), regressions=outcomes["regression"],
                responses=sum(calls.values())-calls["unused"], invalid_replies=calls["invalid"],
                outcomes=dict(outcomes), calls=dict(calls))
    contrasts = {}
    for left, right in (("initial/full", "initial/keyword"), ("rerun/revised", "rerun/keyword"),
                        ("rerun/revised", "rerun/essentials"), ("followup/retry", "rerun/keyword"),
                        ("followup/retry", "rerun/essentials")):
        data = {}
        for label in (left, right):
            stage, arm = label.split("/")
            for i in range(1, 101):
                for model in MODELS:
                    result = rows[stage, str(i), model, arm][0]
                    data[i, model, label] = {"success": result == "success"}
        contrasts[left+" vs "+right] = paired(data, left, right)
    return dict(totals=totals, contrasts=contrasts)


def verify(path=FILE):
    text = path.read_text(encoding="ascii")
    if hashlib.sha256(text.encode("ascii")).hexdigest() != DIGEST:
        raise ValueError("outcome ledger changed")
    return summarize(text)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
