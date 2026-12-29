"""Repository study invariants. Tests never contact a model or execute proposed source."""
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import Mock

import pytest

before = sys.path.copy()
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules"/"benchmarks"))
import repository_cases as cases
import repository_edits as edits
import repository_evidence as evidence
import repository_probe as probe
import repository_focus as focus
import repository_report as report
import repository_study as study
sys.path[:] = before

FILES = {"pkg/a.py": b"def scale(x):\n    return x+1\n",
         "pkg/b.py": b"def offset(x):\n    return scale(x)\n"}
ROW = dict(issue="Correct scale and offset", controls={"control": "pass"},
           source_hash=cases.fingerprint(FILES), fix="f"*40)
EDIT = dict(path="pkg/a.py", start=2, end=2, replacement="return x*2")
SECOND = dict(EDIT, path="pkg/b.py", replacement="return scale(x)+2")


def reply(*items):
    return json.dumps(dict(edits=items))


@pytest.fixture
def scratch():
    # Pytest's numbered-directory links can be inaccessible in remote Windows sessions.
    with tempfile.TemporaryDirectory() as folder:
        yield Path(folder)


def test_selectors_use_parent_symbols_and_complete_lines():
    selections = evidence.spans(FILES, ROW["issue"])
    assert tuple(selections) == evidence.ARMS
    for item in selections.values():
        lines = evidence.shown(FILES, item["trace"])
        assert lines["pkg/a.py"] == {1,2} and "2|    return x+1" in item["source"]
        assert any("scale" in r["symbols"] and r["linked"] for r in item["trace"])
        with pytest.raises(ValueError, match="stale"):
            evidence.shown({**FILES, "pkg/b.py": b"pass\n"}, item["trace"])


def test_atomic_and_normalized():
    trace = evidence.spans(FILES, ROW["issue"])["essentials"]["trace"]
    def propose(content):
        return edits.proposal(FILES, ROW["source_hash"], trace, content)
    status, patch, _ = propose(reply(dict(EDIT, start="2"), SECOND))
    assert status == "parsed" and all(FILES[k] != patch[k] for k in FILES)
    assert b"    return x*2" in patch["pkg/a.py"]
    assert FILES["pkg/a.py"].endswith(b"x+1\n")
    for bad in (EDIT, dict(SECOND, path="../x.py"), dict(SECOND, end=True),
                dict(SECOND, end=3), dict(SECOND, replacement="return ("),
                dict(SECOND, replacement="return new_call(x)"),
                dict(SECOND, replacement="return scale(x)  # only a comment"),
                dict(SECOND, start=1, replacement="def offset(z):\n    return z")):
        assert propose(reply(EDIT, bad))[1] is None
    assert propose('{"edits":[],"edits":'+json.dumps([EDIT])+'}')[1] is None
    with pytest.raises(ValueError, match="drift"):
        edits.proposal(FILES, "0"*64, trace, reply(EDIT))


@pytest.mark.parametrize("controls", [None, {}, {"control":"fail"}, {"other":"pass"}])
def test_missing_or_broken_parent_veto(controls):
    ev = evidence.spans(FILES, ROW["issue"])["keyword"]
    status, patch, _ = edits.check(FILES, ROW, ev, reply(EDIT), lambda _: controls)
    assert status in {"veto","unscored"} and patch is None


@pytest.mark.parametrize("arm", evidence.RETRY)
def test_retry_only_after_visible_rejection(arm):
    ev = evidence.spans(FILES, ROW["issue"])[arm]
    response = dict(content=reply(EDIT), tokens=8, ms=20, stop="stop")
    ask = Mock(return_value=response)
    item, patch = study.attempt(FILES, ROW, ev, ask, lambda _: ROW["controls"], True)
    assert patch and len(item["calls"]) == 1
    ask = Mock(side_effect=[dict(response,content="{}"), response])
    item, patch = study.attempt(FILES, ROW, ev, ask, lambda _: ROW["controls"], True)
    assert patch and len(item["calls"]) == 2
    assert "Correct the original" in ask.call_args.args[0]


def test_all_decisions_locked_before_grading(scratch, monkeypatch):
    visible = {"tests/test_a.py": b"parent"}
    hidden = {"tests/test_a.py": b"held back"}
    ref = {**FILES, EDIT["path"]: b"def scale(x):\n    return x*2\n"}
    row = dict(ROW, visible_hash=cases.fingerprint(visible), hidden_hash=cases.fingerprint(hidden),
               reference_hash=cases.fingerprint(ref), package="pkg/", targets=[EDIT["path"]],
               before={"bug":"fail","control":"pass"})
    monkeypatch.setattr(study, "material", lambda *_: (FILES,visible,hidden))
    monkeypatch.setattr(study, "checkout", lambda *_: ref)
    def run(root, case, files):
        if files["tests/test_a.py"] == b"parent":
            return ROW["controls"]
        choice = json.loads((scratch/(ROW["fix"]+".choice")).read_bytes())
        assert len(choice["decisions"]) == 7
        return {"bug":"pass","control":"fail"}
    monkeypatch.setattr(study, "run", run)
    def ask(prompt, paths):
        assert "held back" not in prompt and "parent" not in prompt
        return dict(content=reply(EDIT), ms=1, tokens=1, stop="stop")
    result = study.evaluate(scratch, row, scratch, ask, "plan")
    assert all(r["line_hit"] and r["target_edit"] and r["status"]=="regression"
               and len(r["calls"])==1 for r in result.values())


def test_roster_and_replay_fail_closed(scratch):
    with pytest.raises(ValueError):
        study.protocol(scratch, [ROW, ROW])
    with pytest.raises(ValueError):
        study.generate(scratch, "local", 1, "test", FILES, True)
    path = scratch/"lock.json"
    study.lock(path, {"version":1})
    with pytest.raises(ValueError, match="drift"):
        study.lock(path, {"version":2})
    with pytest.raises(ValueError):
        cases.checkout(scratch, dict(ROW,repo="../other"), ROW["fix"], "pkg/")


def test_public_comparison_only(monkeypatch):
    for expr in ("pkg.fn()", "pkg._private(1) == 2", "other.fn(1) == 2", "pkg.fn(x) == 2",
                 "pkg.fn(1) == 2\npass", "pkg.fn(1) == 2 or True"):
        with pytest.raises((SyntaxError, ValueError)):
            probe.source("pkg/", json.dumps(dict(comparison=expr)))
    monkeypatch.setattr(probe, "run", Mock(side_effect=[{"a":"fail"}, {"a":"pass"}]))
    content = json.dumps(dict(comparison="pkg.fn(1) == 2"))
    assert probe.grade(None, dict(package="pkg/"), {}, {}, content) == "distinguishes"


def test_labels_resolve_to_the_exact_source_line():
    ev = evidence.spans(FILES, "fix offset")["keyword"]
    context, labels = focus.focus(FILES, "fix offset", ev)
    raw = json.dumps(dict(label="2", replacement="return x*2"))
    patch = focus.normalize(raw, labels)
    assert json.loads(patch)["edits"][0]["path"] == labels["2"][0]
    assert "2|" in context["source"]
    assert focus.normalize(raw, {}) == "{}"
    assert focus.normalize('{"label":"1","label":"2","replacement":""}', labels) == "{}"


def synthetic_results():
    fixes = [f"{i:040x}" for i in range(30)]
    data = dict(roster=[["humanize", f"{i+100:040x}", fix, 1] for i,fix in enumerate(fixes)],
                fields=["status", *report.FIELDS], arms=list(report.NAMES), plan="0"*64,
                probes={f:"invalid" for f in fixes},
                focus={f:["invalid",1,0,0] for f in fixes}, models={})
    for model in study.MODELS:
        results = {}
        for fix in fixes:
            results[fix] = []
            for arm in report.NAMES:
                attempts = 2 if arm.endswith("_retry") else 1
                results[fix].append(["invalid",1,0,0,0,0,0,0,0,attempts,10,42,0,0,0])
        data["models"][model] = dict(weights="a"*64, results=results)
    return data


def test_report_preserves_losses_and_refuses_missing_or_mismatched_pairs():
    data = synthetic_results()
    model = data["models"][study.MODELS[0]]["results"]
    row = model["0"*40]
    row[report.NAMES.index("keyword_retry")] = ["success",1,0,1,1,0,0,0,0,2,10,42,0,1,0]
    row[report.NAMES.index("essentials_retry")][8] = 1
    summary = report.report(data)
    assert summary["arms"]["essentials_retry"]["losses"] == 1
    assert summary["arms"]["essentials_retry"]["attempts"] == 60
    assert summary["arms"]["keyword_retry"]["calls"] == 120
    row[0][2] = 1
    with pytest.raises(ValueError):
        report.report(data)
    row[0][2] = 0
    row.pop()
    with pytest.raises(ValueError):
        report.report(data)
    del model["0"*40]
    with pytest.raises(ValueError):
        report.report(data)


def test_published_table_matches_every_condition():
    docs = Path(__file__).resolve().parents[2]/"docs"
    results = report.report(report.read(docs/"repository-pilot.json"))
    table = (docs/"REPOSITORY-STUDY.md").read_text(encoding="utf8")
    labels = ["Stock with lookup", "Keyword", "Indexed", "Automatic context",
              "Essentials", "Keyword with retry", "Essentials with retry"]
    for name,label in zip(report.NAMES, labels):
        arm = results["arms"][name]
        row = [label, arm["file_hit"]//2, arm["line_hit"]//2, arm["invalid"], arm["accepted"],
               arm["target_edit"], arm.get("success",0)]
        assert "| " + " | ".join(map(str,row)) + " |" in table
    assert sum(r["attempts"] for r in results["arms"].values()) == 420
    assert sum(r.get("success",0) for r in results["arms"].values()) == 0
    assert results["focus"]["line_hit"] == 13
    assert results["probes"] == {"no_failure":2, "reference_failed":28}
