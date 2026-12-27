import json
from pathlib import Path
import sys

import pytest

HERE = Path(__file__).resolve().parents[2] / "modules/benchmarks"
sys.path.insert(0, str(HERE))
import repair_loop as loop
import issue_audit

CAPTURE = HERE / "loop-qwen.jsonl"


def test_replay_and_retry_cost():
    report = loop.replay(CAPTURE)
    arms = report["arms"]
    assert report["indexed_vs_keyword"]["retry"] == dict(wins=["market/delivery"], losses=[], ties=11)
    for name, recovered in (("keyword", 3), ("behavior", 4)):
        assert arms[name + "_first"]["calls"] == 12
        assert arms[name + "_verified"]["released"] == 0
        retry = arms[name + "_retry"]
        assert retry["calls"] == 24
        assert retry["recovered"] == retry["passed"] == recovered
        assert retry["incorrect_releases"] == 0


@pytest.mark.parametrize("problem", ["missing", "order", "extra", "context", "usage", "answer", "weight"])
def test_reject_invalid_retry_chain(tmp_path, problem):
    rows = [json.loads(line) for line in CAPTURE.read_bytes().splitlines()]
    if problem == "missing":
        rows.pop()
    elif problem == "order":
        rows[2], rows[3] = rows[3], rows[2]
    elif problem == "extra":
        rows.append(rows[-1])
    elif problem == "context":
        rows[2]["ids"] = []
    elif problem == "usage":
        rows[1]["inputs"] = -1
    elif problem == "weight":
        rows[0]["weights"] = "0" * 64
    else:
        rows[1]["answer"] = "{}"
    log = tmp_path / "capture"
    log.write_text("\n".join(map(json.dumps, rows)), encoding="utf8")
    with pytest.raises(ValueError):
        loop.replay(log)


def test_no_execution_and_separate_extra_score():
    meta, text, funcs, base = next(loop.plan())
    def evaluate(expr):
        answer = dict(expression=expr, file="checkout.py", function="delivery")
        return loop.assess(funcs, base, dict(stop="stop", answer=json.dumps(answer), ms=1, inputs=1, outputs=1))
    assert evaluate("open('oops')")["status"] == "invalid"
    assert evaluate("subtotal >= 6000")["passed"]
    limited = evaluate("(subtotal % 6002) >= 6000")
    assert limited["accepted"] and limited["extra_failed"] and not limited["passed"]


def test_issue_breakdown():
    study = json.loads((HERE / "issue_runs.json").read_bytes())
    counts = issue_audit.study(study, "primary")["target_complete"]
    assert counts["essentials"]["total"] == counts["keyword"]["total"] == 19
    assert [counts[a]["clean"] for a in ("keyword", "essentials")] == [18, 16]
    assert counts["essentials"]["lost_to_regressions"] == [
        dict(issue="d92f081", seed=s, controls_broken=5) for s in issue_audit.SEEDS]

def test_external_capture_pinning(tmp_path):
    log = tmp_path / "trial.jsonl"
    log.write_bytes(CAPTURE.read_bytes())
    assert loop.replay(log, loop.BUNDLED_SHA256) == loop.replay(CAPTURE)
    log.write_bytes(log.read_bytes() + b" ")
    with pytest.raises(ValueError, match="digest"):
        loop.replay(log, loop.BUNDLED_SHA256)
