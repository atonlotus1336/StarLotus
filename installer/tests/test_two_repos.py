"""Check the reported outcomes without running any upstream or generated code."""

import json
from pathlib import Path

import pytest

RECORD = Path(__file__).resolve().parents[2] / "modules/benchmarks/two-repos.json"
ARMS = ["stock", "keyword", "essentials", "level3"]


def totals(data):
    rows = data["trials"]
    assert [(r["project"], r["arm"]) for r in rows] == [
        (project, arm)
        for project, order in (("packaging", ARMS), ("click", ARMS[::-1]))
        for arm in order
    ]
    for row in rows:
        controls = data["controls"][row["project"]]
        base = controls["base"]
        assert controls["reference"] == dict.fromkeys(base, True)
        assert all(value is not key.startswith("target") for key, value in base.items())
        result = row["checks"]
        if result is None:
            assert row["outcome"] == "no_submission" and not row["edits"]
        else:
            assert result.keys() == base.keys()
            assert all(result[k] is True for k in base if base[k])
            assert row["outcome"] == (
                "passed" if result == controls["reference"] else "failed"
            )
        assert row["lookups"] and 1 <= len(row["usage"]) <= 4
    for arm in ARMS:
        pair = [r for r in rows if r["arm"] == arm]
        assert pair[0]["outcome"] == "passed" and len(pair[0]["edits"]) == 2
        assert pair[1]["outcome"] == ("failed" if arm == "level3" else "no_submission")
        yield tuple(sum(u[i] for r in pair for u in r["usage"]) for i in (0, 1))


def test_upstream_comparison():
    assert list(totals(json.loads(RECORD.read_bytes()))) == [
        (18208, 1176),
        (22042, 1605),
        (16507, 1083),
        (19327, 1281),
    ]


def test_unchanged_click_edit_cannot_claim_success():
    data = json.loads(RECORD.read_bytes())
    data["trials"][4]["outcome"] = "passed"
    with pytest.raises(AssertionError):
        list(totals(data))
