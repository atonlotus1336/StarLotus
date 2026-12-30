"""Freeze the paired totals and reject mismatched outcomes."""
import sys
from pathlib import Path

import pytest

before = sys.path[:]
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules/benchmarks"))
import decision_audit as audit
sys.path[:] = before


def test_paired_file_decisions():
    report = audit.summarize(audit.load())
    assert report["repositories"] == 11
    assert report["interval_points"] == [-11.67, 20.0]
    assert report["essentials_vs"]["keyword"] == dict(win=8, loss=6, tie=46, different=19)
    assert [(a["correct"], a["pass"], a["regression"], a["graded_slots"], a["tokens"])
            for a in report["arms"].values()] == [
        (39, 1, 1, 12, 143925), (45, 1, 1, 12, 178820), (47, 1, 3, 12, 184692)]


@pytest.mark.parametrize("change", ["duplicate", "missing", "receipt", "unavailable", "timeout", "controls"])
def test_reject_mismatches(change):
    data = audit.load()
    case = next(r for r in data if not r["graded"])
    arms = case["calls"][audit.MODELS[0]]
    if change == "duplicate":
        data[1] = data[0]
    elif change == "missing":
        del arms["keyword"]
    elif change == "receipt":
        arms["stock"]["requests"][0]["response"] = "unknown"
    elif change == "unavailable":
        arms["essentials"]["grade"] = "pass"
    elif change == "timeout":
        arms["keyword"]["requests"][0]["ms"] = -1
    else:
        next(r for r in data if r["graded"])["controls"] = 0
    with pytest.raises(ValueError):
        audit.summarize(data)
