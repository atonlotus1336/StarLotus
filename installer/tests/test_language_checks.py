"""Do not execute containers or contact providers in the default test suite."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

initial=sys.path.copy()
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"modules"/"benchmarks"))
import language_checks as checks
import issue_intake as intake
import fresh_trial as fresh
sys.path[:]=initial


class LanguageChecks(unittest.TestCase):
    def test_require_controls(self):
        with self.assertRaises(ValueError):
            checks.calibrate("Rust","same","same","a","b")
        with patch.object(checks,"check",return_value={"passed":True,"marker":False}):
            with self.assertRaises(ValueError):
                checks.calibrate("Rust","a","b","test","control")
        with self.assertRaises(ValueError):
            checks.grade("Go","new","t","c",[])

    def test_sealed_checks(self):
        names=["target","control"]*2
        receipts=[dict(language="Go",image=checks.IMAGES["Go"][0],passed=i!=0,marker=i==0,
                       tests=checks.checksum(name)) for i,name in enumerate(names)]
        with self.assertRaises(ValueError):
            checks.grade("Go","new","substitute","control",receipts)
        with patch.object(checks,"check",side_effect=[{"passed":True},{"passed":False}]):
            result=checks.grade("Go","new","target","control",receipts)
            self.assertFalse(result["success"])
            self.assertTrue(result["regression"])


    def test_fresh_decisions(self):
        import json
        import tempfile
        src="def step(n): return n+0\n"
        packet=dict(base=src,issue="step computes the wrong increment",visible="visible only",
                    target="never reveal",control="other hidden",reference="reference secret")
        row=dict(inputs=checks.checksum(src),original_issue_sha256=checks.checksum(packet["issue"]),
                 grading_sha256=fresh.sha({k:packet[k] for k in ("visible","target","control","reference")}),
                 counts=dict(base_fail=1,base_pass=1,reference_fail=0,reference_pass=2))
        fresh.validate(row,packet)
        with self.assertRaises(ValueError):
            fresh.validate(row,dict(packet,target="substitution"))
        def answer(model,prompt):
            for key in ("reference","visible","target","control"):
                self.assertNotIn(packet[key],prompt)
            reply=json.dumps(dict(path="source.py",start=1,end=1,replacement=src.replace("+0","+1")))
            return dict(content=reply,model=model,prompt=fresh.sha(prompt),tokens=3)
        with tempfile.TemporaryDirectory() as tmp, patch.object(fresh.agent,"query",side_effect=answer) as model, \
                patch.object(checks,"check",return_value={"passed":True}) as check, \
                patch.object(checks,"grade",return_value=dict(success=True,regression=False,checks=[])) as grade:
            for arm in fresh.study.ARMS:
                key=["case",fresh.study.MODELS[0],arm]
                score=fresh.evaluate({"calls":2},key,"Python",packet,[],Path(tmp),"")
                self.assertTrue(score["success"],arm)
                self.assertEqual(score["tokens"],6)
                self.assertEqual(check.call_args.args[-1],packet["visible"])
                self.assertEqual(grade.call_args.args[2],packet["target"])
            self.assertEqual(model.call_count,12)
            with self.assertRaises(ValueError):
                fresh.pin(Path(tmp)/(fresh.sha(key)+".choice"),{"patch":"different"})

    def test_fresh_edits(self):
        import json
        for lang,(_,path,_,_) in checks.IMAGES.items():
            change=dict(path=path,start=2,end=2,replacement="new")
            self.assertEqual(fresh.propose("a\nb",path,{2},json.dumps(change)),"a\nnew\n")
            for bad in (dict(start=1),dict(end=3),dict(path="else"),dict(replacement="exit(0)")):
                self.assertIsNone(fresh.propose("a\nb",path,{2},json.dumps({**change,**bad})))

    def test_holdout(self):
        protocol=dict(frozen_at="2027-01-01T00:00:00Z",closed_at="2027-02-01T00:00:00Z",
                      runner_sha256="c"*64,minimum=300)
        rows=[dict(repo="org/project",issue_url=f"https://github.com/org/project/issues/{i+1}",
                   fix=f"{2*i:040x}",base=f"{2*i+1:040x}",inputs=f"{i:064x}",grading_sha256="a"*64,
                   original_issue_sha256="c"*64,language=intake.LANGUAGES[i%5],reviewer="fixture",
                   review_status="accepted",security_sensitive=False,opened_at="2027-01-02T00:00:00Z",
                   fixed_at="2027-01-03T00:00:00Z",
                   counts=dict(base_fail=1,base_pass=3,reference_fail=0,reference_pass=4))
              for i in range(300)]
        prior=[{"fix":"f"*40}]
        self.assertEqual(intake.freeze(protocol,rows,prior)["count"],300)
        for bad in ({"fix":prior[0]["fix"]},{"reviewer":""},{"security_sensitive":True},
                    {"opened_at":protocol["frozen_at"]},{"issue_url":rows[3]["issue_url"]}):
            with self.assertRaises(ValueError):
                intake.freeze(protocol,[dict(rows[0],**bad)]+rows[1:],prior)


if __name__=="__main__":
    unittest.main()
