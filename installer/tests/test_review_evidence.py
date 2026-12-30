"""Only local aggregates leave the diary, study and host test readers."""
from contextlib import closing
import json
from pathlib import Path
import runpy
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
public_report = runpy.run_path(str(ROOT / "tools/host-coverage.py"))["public_report"]
before = sys.path.copy()
sys.path.insert(0, str(ROOT / "modules/benchmarks"))
from document_queries import evaluate
import field_sessions
from field_progress import progress
from screen_progress import summarize

sys.path[:] = before


def test_public_report(tmp_path):
    path = tmp_path / "checks.xml"
    path.write_text('<testsuite><testcase name="test_codex_app_server" classname="test_local_integrations">'
                    '<failure message="private">details</failure></testcase>'
                    '<testcase name="test_codex_app_server" classname="test_local_integrations"/>'
                    '<testcase name="test_pi_session[False]" classname="test_local_integrations">'
                    '<skipped message="private"/></testcase></testsuite>')
    evidence = public_report(path)
    assert "private" not in json.dumps(evidence)
    assert evidence["hosts"]["codex"]["runtime"] == "failed"
    assert evidence["hosts"]["pi"]["runtime"] == "host unavailable/skipped"
    path.write_text("<testsuite/>")
    with pytest.raises(ValueError):
        public_report(path)


def test_field_progress(tmp_path):
    assert progress()["ordinary"] is None and progress()["submitted"] is None
    diary = tmp_path / "sessions.db"
    field_sessions.init(diary)
    with closing(field_sessions.connect(diary)) as db:
        for key, kind, normal in [("private", "ordinary", True), ("b", "demo", True),
                                  ("c", "ordinary", False)]:
            field_sessions.start(db, key, "pi", "essentials", kind, "private", normal)
            field_sessions.finish(db, key, "pi", "passed", "voluntary", 0, "correct")
    result = progress(diary)
    assert "private" not in json.dumps(result)
    assert result["ordinary"]["pi"]["remaining"] == 49
    assert result["ordinary"]["pi"]["arms"]["essentials"]["rate"] == 1
    roster = tmp_path / "issues.json"
    roster.write_text("[]")
    assert progress(roster=roster)["submitted"] == 0
    roster.write_text(json.dumps([{"issue_url": "duplicate"}] * 2))
    with pytest.raises(ValueError):
        progress(roster=roster)


def test_cutoff():
    cutoff = "2026-02-01T00:00:00Z"
    row = dict(url="https://github.com/example/project/issues/1", created=cutoff)
    later = dict(row, created="2026-02-01T00:00:01Z")
    report = summarize([dict(rows=[row, later]), dict(rows=[dict(later, closed=True)])], cutoff)
    assert report["candidates"] == report["closed"] == 1
    assert "github" not in json.dumps(report)


def test_guide_benchmark():
    scores = evaluate()
    assert scores["questions"] >= 100
    assert scores["current"]["top1"] > scores["previous"]["top1"]
    assert scores["current"]["top3"] >= scores["previous"]["top3"]
    assert scores["current"]["mrr10"] > scores["previous"]["mrr10"]
    assert scores["gained"] - scores["lost"] == scores["current"]["top1"] - scores["previous"]["top1"]


def test_snapshot_scores_do_not_disclose_private_hits(tmp_path):
    from document_queries import build, questions, snapshot_scores
    labels, cases = questions()
    files = [ROOT / "docs" / key for key in labels]
    secret = tmp_path / "private-notes.md"
    secret.write_text("# Private fixture\n" + cases[0][1], encoding="utf8")
    source = tmp_path / "mixed.db"
    build(source, "Private fixture", files + [secret])
    before = source.read_bytes()
    result = snapshot_scores(source, "Private fixture")
    assert result["questions"] == len(cases)
    assert secret.name not in json.dumps(result) and "Private fixture" not in json.dumps(result)
    assert source.read_bytes() == before
    with pytest.raises(ValueError):
        snapshot_scores(source, "Wrong")
    other = tmp_path / "incomplete.db"
    build(other, "Test", [secret])
    with pytest.raises(ValueError, match="lacks"):
        snapshot_scores(other, "Test")
