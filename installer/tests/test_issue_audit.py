"""A missing pair, unscored regression or claimed success cannot vanish from the pilot."""
import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "modules/benchmarks"
auditor = runpy.run_path(str(HERE / "issue_audit.py"))
audit = auditor["audit"]
study = auditor["study"]


def test_paired_pilot():
    data = json.loads((HERE / "click-pilot.json").read_bytes())
    totals = audit(data)
    assert sum(row["attempts"] for row in totals.values()) == 8
    assert sum(row["scored"] for row in totals.values()) == 5
    assert all(row["passed"] == 0 for row in totals.values())


@pytest.mark.parametrize("damage", ["omission", "false_pass", "error_as_clean", "negative_tokens"])
def test_reject_damaged_pilot(damage):
    data = json.loads((HERE / "click-pilot.json").read_bytes())
    rows = data["trials"]
    if damage == "omission":
        rows.pop()
    elif damage == "false_pass":
        rows[-1]["outcome"] = "passed"
    elif damage == "error_as_clean":
        rows[0]["regressions"] = []
    else:
        rows[0]["output"] = -1
    with pytest.raises(ValueError):
        audit(data)


def test_published_study_tables():
    data = json.loads((HERE / "issue_runs.json").read_bytes())
    doc = (HERE.parents[1] / "docs/PAIRED-ISSUES.md").read_text(encoding="utf8")
    main, extra = study(data, "primary"), study(data, "multi")
    for result in (main, extra):
        assert "\n".join(result["table"]) in doc
    assert (main["wins"], main["losses"], main["ties"]) == (2, 4, 84)
    assert main["interval_pp"] == [-8.89, 3.33]
    assert extra["ties"] == 15
    assert data["primary"]["issues"].keys().isdisjoint(data["multi"]["issues"])
    assert all(case["reference_files"] > 1 for case in data["multi"]["issues"].values())


@pytest.mark.parametrize("damage", ["omit", "duplicate", "false_pass", "unscored", "tokens", "receipt"])
def test_reject_damaged_study(damage):
    data = json.loads((HERE / "issue_runs.json").read_bytes())
    rows = data["primary"]["attempts"]
    column = data["columns"].index
    if damage == "omit":
        rows.pop()
    elif damage == "duplicate":
        rows[1] = rows[0]
    elif damage == "false_pass":
        failed = next(r for r in rows if r[column("status")] == "failed_tests")
        failed[column("status")] = "pass"
    elif damage == "unscored":
        missing = next(r for r in rows if r[column("status")] == "no_submission")
        missing[column("regressions")] = 0
    elif damage == "receipt":
        rows[1][column("receipt_sha256_base64")] = rows[0][column("receipt_sha256_base64")]
    else:
        rows[0][column("input_tokens")] = -1
    with pytest.raises(ValueError):
        study(data, "primary")
