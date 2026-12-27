"""Offline checks of the frozen holdout. No provider or GitHub access."""
from pathlib import Path
import json
import sys
from unittest.mock import Mock

import pytest

original = sys.path.copy()
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"modules"/"benchmarks"))
import prospective as p
import prospective_intake as queue
sys.path[:] = original

START = "2021-01-01T00:00:00Z"
END = "2021-02-01T00:00:00Z"


def test_freeze_drift(tmp_path):
    ledger = tmp_path/"ledger.json"
    ledger.write_text(json.dumps([dict(fix="f"*40)]))
    root = tmp_path/"study"
    locked = p.initialize(root,ledger)
    assert p.locked(root,locked["digest"])[0]["primary"]==["retry","keyword"]
    with pytest.raises(FileExistsError):
        p.initialize(root,ledger)
    with pytest.raises(ValueError):
        p.locked(root,"e"*64)
    (root/"prior.json").write_text('[{"fix":"fake"}]')
    with pytest.raises(ValueError):
        p.locked(root,locked["digest"])


def test_balanced_reviewed_roster():
    prior=[dict(fix="f"*40)]
    protocol=p.design(prior,START)
    rows=[dict(repo="org/project",issue_url=f"https://github.com/org/project/issues/{i+1}",
               fix=f"{2*i:040x}",base=f"{2*i+1:040x}",inputs=f"{i:064x}",grading_sha256="a"*64,
               original_issue_sha256=f"{500+i:064x}",language=list(p.QUOTAS)[i%5],reviewer="reviewer",
               review_status="accepted",security_sensitive=False,opened_at="2021-01-02T00:00:00Z",
               fixed_at="2021-01-04T00:00:00Z",independent_review=True,approved_public=True,
               fix_url=f"https://github.com/org/project/pull/{i+501}",fix_author="author",
               review_sha256="c"*64,counts=dict(base_fail=1,base_pass=1,reference_fail=0,reference_pass=2))
          for i in range(300)]
    assert p.roster(protocol,prior,rows,END)["count"]==300
    for change in (dict(language="Rust"),dict(fix=prior[0]["fix"]),dict(approved_public=False),
                   dict(fix_author="Reviewer"),dict(independent_review=False),dict(opened_at=START),
                   dict(original_issue_sha256=rows[1]["original_issue_sha256"])):
        with pytest.raises(ValueError):
            p.roster(protocol,prior,[dict(rows[0],**change)]+rows[1:],END)


def test_queue_cutoff_and_privacy():
    a,b=map(p.intake.moment,(START,END))
    item=dict(html_url="https://github.com/org/repo/issues/3",created_at=START,closed_at=None,
              body="excluded",state="open")
    assert queue.candidate(item,"Python",a,b) is None
    item.update(created_at="2021-01-03T00:00:00Z")
    assert "body" not in queue.candidate(item,"Python",a,b)
    assert queue.candidate(dict(item,pull_request={}),"Python",a,b) is None


def test_retry_only_on_visible_failure():
    first=dict(content="bad",tokens=1)
    ask=Mock(return_value=dict(content="corrected",tokens=2))
    assert p.select(first,str,lambda _:True,ask)[0]=="bad"
    ask.assert_not_called()
    candidate,records=p.select(first,str,lambda v:v=="corrected",ask)
    assert candidate=="corrected" and len(records)==2
    ask.assert_called_once_with("Parent checks failed.")
    assert p.select(first,str,lambda _:False,ask)[0] is None
    assert p.select(first,lambda _:None,lambda _:True,ask)[0] is None


def test_no_scores_on_partial_data():
    plan=dict(schedule=[["fix","model","retry"]])
    assert p.statistics(plan,[])==dict(complete=False,missing=1)


def test_seal_before_hidden(tmp_path,monkeypatch):
    model=p.study.MODELS[0]
    packet=dict(issue="Fix step",base="base",visible="visible",target="secret",control="hidden")
    key=["id",model,"retry"]
    initial=dict(content="proposal",tokens=2,model=model)
    p.pin(tmp_path/(p.sha(["id",model,"essentials"])+"-0.json"),initial)
    monkeypatch.setattr(p.base,"evidence",lambda *args:({1},"context"))
    monkeypatch.setattr(p.base,"propose",lambda *args:"candidate")
    monkeypatch.setattr(p.checks,"check",lambda lang,code,suite:dict(passed=suite=="visible"))
    def grade(lang,chosen,target,control,receipts):
        assert (tmp_path/(p.sha(key)+".choice")).is_file()
        assert (target,control)==("secret","hidden")
        return dict(success=True,regression=False,checks=[])
    monkeypatch.setattr(p.checks,"grade",grade)
    assert p.conditional({},key,"Python",packet,[],tmp_path)["success"]

def test_complete_paired_schedule():
    prior=[dict(fix="f"*40)]
    plan=p.design(prior,START)
    plan["schedule"]=[[str(i),m,arm] for i in range(300) for m in plan["models"]
                      for arm in plan["policies"]]
    digest=p.sha(plan)
    rows=[]
    for key in plan["schedule"]:
        n=int(key[0])
        passed=n<(90 if key[-1]=="retry" else 30)
        rows.append(dict(key=key,language=list(p.QUOTAS)[n%5],plan=digest,success=passed,
                         patch="sample",status="success" if passed else "failed",regressions=0,
                         calls=[dict(visible=True)],seconds=1,tokens=1))
    assert len(rows)==7200
    report=p.statistics(plan,rows)
    assert report["complete"] and report["meets_prespecified_criteria"]
    assert report["primary"]["difference"]==pytest.approx(.2)
    for row in rows:
        if row["key"][2]=="retry":
            row["regressions"]=1
            row["success"]=False
            row["status"]="failed"
    assert not p.statistics(plan,rows)["meets_prespecified_criteria"]
    with pytest.raises(ValueError):
        p.statistics(plan,rows+[rows[0]])
