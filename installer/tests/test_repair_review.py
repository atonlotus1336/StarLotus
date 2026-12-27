import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "modules/benchmarks"))
import repair_review as review


def fixture():
    before = dict(suite="b"*64, checks={"target": "fail", "old": "pass"})
    plan = dict(issue="case", base="a"*40, command="trusted runner", before=before)
    frozen = review.freeze(plan)
    items = []
    for value in ("bad", "good"):
        diff = "--- a/x\n+++ b/x\n@@ -1 +1 @@\n-old\n+" + value + "\n"
        patch = review.sha(diff)
        after = dict(suite=before["suite"], checks={"target": "pass", "old": "fail" if not items else "pass"})
        attempt = dict(plan=frozen, diff=diff, retrieval=[dict(id="item", sha256="c"*64)],
                       guard=dict(decision="no_match", detail="write", patch=patch),
                       run=dict(command=plan["command"], patch=patch, after=after, log="test log"))
        items.append(dict(previous=review.digest(items[0]) if items else None, attempt=attempt))
    return dict(plan=plan, attempts=items), frozen


def test_chain_regressions_and_tampering(tmp_path):
    bundle, frozen = fixture()
    path = tmp_path / "record.json"
    report = review.record(path, bundle, frozen)
    assert report["attempts"][0]["regressions"] == ["old"]
    assert report["attempts"][0]["feedback"] == ["old"]
    assert report["accepted"]
    saved = json.loads(path.read_bytes())
    assert review.replay(saved, frozen, report["bundle"]) == report
    saved["evidence"]["attempts"][1]["attempt"]["run"]["log"] = "changed"
    with pytest.raises(ValueError):
        review.replay(saved, frozen, report["bundle"])
    with pytest.raises(FileExistsError):
        review.record(path, bundle, frozen)


@pytest.mark.parametrize("kind", ["diff", "suite", "base", "checks", "prior", "skip", "guard", "command"])
def test_refuse_unmatched_evidence(kind):
    bundle, frozen = fixture()
    row = bundle["attempts"][1]
    attempt = row["attempt"]
    run = attempt["run"]
    if kind == "diff":
        attempt["diff"] += "+extra\n"
    elif kind == "suite":
        run["after"]["suite"] = "1" * 64
    elif kind == "base":
        bundle["plan"]["issue"] = "another"
    elif kind == "checks":
        del run["after"]["checks"]["old"]
    elif kind == "prior":
        row["previous"] = None
    elif kind == "skip":
        run["after"]["checks"]["old"] = "skipped"
    elif kind == "guard":
        attempt["guard"]["patch"] = "d" * 64
    else:
        run["command"] = "different"
    with pytest.raises(ValueError):
        review.review(bundle, frozen)


@pytest.mark.parametrize("decision", ["deny", "ask", "absent"])
def test_never_retry_around_guard_hold(decision):
    bundle, frozen = fixture()
    item = bundle["attempts"][0]
    item["attempt"]["guard"]["decision"] = decision
    bundle["attempts"][1]["previous"] = review.digest(item)
    with pytest.raises(ValueError):
        review.review(bundle, frozen)
    bundle["attempts"].pop()
    result = review.review(bundle, frozen)
    assert not result["accepted"] and result["attempts"][0]["reason"] == "guard_hold"
    item["attempt"]["run"] = None
    assert review.review(bundle, frozen)["attempts"][0]["regressions"] is None
