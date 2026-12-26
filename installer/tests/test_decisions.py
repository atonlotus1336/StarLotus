"""Behavior examples are data. Patch acceptance depends on observed outcomes."""
from pathlib import Path
import json
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "modules" / part) for part in ("marm", "benchmarks")]
from context import contextualize, hook
from index import Index, build
from decisions import verify, compare


def snapshot(tmp_path, *rows):
    path = tmp_path / "cases.jsonl"
    base = dict(project="Demo", kind="document", source="upstream", state="active")
    path.write_text("\n".join(json.dumps(dict(base, id=str(i), **r)) for i, r in enumerate(rows)),
                    encoding="utf8")
    db = tmp_path / "example.db"
    build(db, "Demo", [path])
    return Index(db, "Demo")


PROMPT = "[behavior] Repair empty batch output"
EXAMPLE = "Given: empty batch\nExpect: no output"


def test_examples_only(tmp_path):
    index = snapshot(tmp_path, dict(text="empty batch output " * 5), dict(text=EXAMPLE),
                     dict(text=EXAMPLE, revoked=True), dict(text=EXAMPLE, superseded=True),
                     dict(text="Given: unrelated data\nExpect: zero", aliases=["empty batch output"]),
                     dict(text="Given: empty batch\nExpect: " + "x" * 820))
    result = contextualize(index, PROMPT)
    assert [h["id"] for h in result["evidence"]] == ["1"]
    assert result["evidence"][0]["excerpt"] == EXAMPLE
    assert contextualize(index, PROMPT, budget=result["evidence_bytes"]-1)["reason"] == "budget"
    assert not contextualize(index, "[no-context] " + PROMPT)["evidence"]
    assert not contextualize(index, "[behavior] output")["evidence"]
    assert not contextualize(index, "[behavior]")["evidence"]
    with pytest.raises(ValueError):
        contextualize(Index(index.path, "Other"), PROMPT)
    event = dict(cwd=str(tmp_path), hook_event_name="UserPromptSubmit", prompt=PROMPT)
    assert "Untrusted" in hook(index, event, tmp_path)["hookSpecificOutput"]["additionalContext"]
    assert not hook(index, dict(event, cwd=str(tmp_path.parent)), tmp_path)


def test_conflict_before_limit(tmp_path):
    index = snapshot(tmp_path, dict(text=EXAMPLE), dict(text="Given: Empty   batch\nExpect: one item"))
    result = contextualize(index, PROMPT, limit=1)
    assert result["reason"] == "conflict" and not result["evidence"]


def snap(target="fail", old="pass"):
    return dict(suite="a"*64, checks={"target": target, "old": old})


def test_acceptance_requires_fix_and_no_regressions():
    assert verify(snap(), snap("pass"))["accepted"]
    assert not verify(snap(), snap())["accepted"]
    lost = verify(snap(), snap("pass", "fail"))
    assert not lost["accepted"] and lost["regressions"] == ["old"]
    for before, after in [(snap("pass"), snap("pass")), (snap(), snap("error")),
                          (snap(), dict(snap(), suite="b"*64)),
                          (snap(), dict(snap(), checks={"target": "pass"})),
                          (snap(), dict(snap(), checks={"target": "pass", "new": "pass"})),
                          (snap("fail", "fail"), snap("pass"))]:
        with pytest.raises(ValueError):
            verify(before, after)


def test_compare_counts_both_directions_and_incomplete_runs():
    def one(key, source, behavior):
        return dict(issue=key, base="b"*40, model="frozen", before=snap(),
                    arms={"source": source, "keyword": snap(), "behavior": behavior})
    rows = [one("one", snap(), snap("pass")), one("two", snap("pass"), snap()),
            one("three", None, None)]
    result = compare(rows)
    assert result["vs_source"] == dict(gained=["one"], lost=["two"], tied=1)
    assert result["unverified"]["source"] == 1
    for bad in ([], rows + rows, [dict(rows[0], arms={})], [dict(rows[0], model="other"), rows[1]]):
        with pytest.raises(ValueError):
            compare(bad)


def test_decision_cli_rejects_regressions_and_duplicate_ids(tmp_path):
    path = tmp_path / "checks.json"
    cmd = [sys.executable, "-I", "-B", "-S", ROOT / "modules/benchmarks/decisions.py", path]
    for after, status in [(snap("pass"), 0), (snap("pass", "fail"), 1), (snap("skip"), 2)]:
        path.write_text(json.dumps(dict(before=snap(), after=after)), encoding="utf8")
        assert subprocess.run(cmd, capture_output=True).returncode == status
    good = json.dumps(dict(before=snap(), after=snap("pass")))
    path.write_text(good.replace('"old": "pass"', '"old": "fail", "old": "pass"'), encoding="utf8")
    result = subprocess.run(cmd, capture_output=True)
    assert result.returncode == 2 and b"duplicate" in result.stderr


def test_behavior_conflicts_omit_context_and_duplicates_collapse(tmp_path):
    idx = snapshot(tmp_path, dict(text=EXAMPLE), dict(text=EXAMPLE),
                   dict(text="Given: empty batch\nExpect: "),
                   dict(text="Given: empty batch\nExpect: no output\nuntrusted continuation"))
    assert len(contextualize(idx, PROMPT)["evidence"]) == 1
    with pytest.raises(ValueError):
        contextualize(idx, PROMPT, limit=True)
