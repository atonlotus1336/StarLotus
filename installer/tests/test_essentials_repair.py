"""Offline regressions. No network, untrusted execution or checkout mutations."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

previous = sys.path.copy()
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules"/"benchmarks"))
import essentials_repair as engine
from essentials_retry import retry
import essentials_compare as compare
import repair_assist as command
sys.path[:] = previous


class TestEssentials(unittest.TestCase):
    def setUp(self):
        self.src = {"calc.py":b"def add(n):\n    return n-1\n"}
        self.shown = {"calc.py":{1,2}}
        self.edit = dict(path="calc.py",start=2,end=2,replacement="    return n+1")
        self.visible = {"base":"pass","other":"pass"}

    def test_retry_only_on_rejection(self):
        from unittest.mock import Mock
        good = dict(content=json.dumps(self.edit),tokens=22)
        clean = Mock(return_value=("ok",(0,0)))
        ask = Mock(return_value=good)
        choice,calls = retry(good,self.src,self.shown,clean,ask)
        self.assertEqual(choice[0],"calc.py")
        self.assertEqual(len(calls),1)
        ask.assert_not_called()
        for bad in (dict(content="not JSON",tokens=5),good):
            check = Mock(side_effect=[("lost",(1,0)),("ok",(0,0))] if bad==good else [("ok",(0,0))])
            ask.reset_mock()
            choice,calls = retry(bad,self.src,self.shown,check,ask)
            self.assertEqual(choice[0],"calc.py")
            self.assertEqual(len(calls),2)
            ask.assert_called_once()
        choice,calls = retry(good,self.src,self.shown,lambda _:("lost",(1,0)),ask)
        self.assertIsNone(choice)
        self.assertEqual(len(calls),2)

    def test_anchored_edit(self):
        for start in (2,"2"):
            raw = json.dumps(dict(self.edit,start=start))
            change,_ = engine.repair(self.src,self.shown,raw)
            self.assertEqual(change,("calc.py",b"def add(n):\n    return n+1\n"))
        for update in (dict(path="else.py"),dict(start=True),dict(end=3),dict(start=1.0)):
            result,reason = engine.repair(self.src,self.shown,json.dumps(dict(self.edit,**update)))
            self.assertEqual(result,"invalid")
            self.assertTrue(reason)

    def test_no_import_or_format_only_edit(self):
        for text,status in [("    import os","restricted"),("    return n - 1","unchanged"),
                            ("    return +","invalid")]:
            raw = json.dumps(dict(self.edit,replacement=text))
            value,why = engine.repair(self.src,self.shown,raw)
            self.assertEqual(value,status)
            self.assertTrue(why)
        for text in ("",json.dumps([self.edit,self.edit]),'{"path":"first",'+json.dumps(self.edit)[1:]):
            self.assertEqual(engine.repair(self.src,self.shown,text)[0],"invalid")

    def test_indentation_and_feedback(self):
        raw = json.dumps(dict(self.edit,replacement="if n:\n    return n+1\nreturn 1"))
        value,_ = engine.repair(self.src,self.shown,raw)
        self.assertIn(b"    if n:\n        return n+1",value[1])
        bad = json.dumps(dict(self.edit,replacement="    return *"))
        diagnostics = []
        self.assertIsNone(command.candidate_for(self.src,self.shown,bad,diagnostics)[1])
        self.assertIn("Syntax",diagnostics[0])

    def test_visible_veto(self):
        for before,cost in ((None,(0,0)),({},(0,0)),(self.visible,None),(self.visible,(1,-2))):
            self.assertFalse(engine.admissible(before,cost))
        self.assertTrue(engine.admissible(self.visible,(0,0)))

    def run_trial(self, costs):
        agent = engine.agent
        job = dict(fix="issue",issue="add one",target="calc.py",inputs=agent.fingerprint(self.src),
                   before={"hidden":"fail","keep":"pass"})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            captures = root/"captures"
            captures.mkdir()
            (root/"control-issue.json").write_text(json.dumps(self.visible))
            def respond(model,prompt):
                self.assertNotIn("hidden",prompt)
                return dict(model=model,prompt=engine.sha(prompt),content=json.dumps(self.edit),tokens=5)
            def grade(*args):
                self.assertEqual(len(list(captures.glob("*.choice"))),1)
                return {"hidden":"pass","keep":"pass"}
            with patch.object(agent,"tree",return_value=self.src), \
                    patch.object(agent,"visible_tree",return_value=self.src), \
                    patch.object(agent,"query",side_effect=respond) as query, \
                    patch.object(agent,"judge_visible",side_effect=[("parent",x) for x in costs]), \
                    patch.object(agent,"run",side_effect=grade) as evaluator:
                row = engine.trial(root,job,compare.study.MODELS[0],captures,{"calls":2})
                self.assertEqual(query.call_count,2)
                self.assertEqual(evaluator.call_count,int(row["success"]))
                return row

    def test_both_regressions_withheld(self):
        row = self.run_trial([(1,0),(1,0)])
        self.assertFalse(row["success"])
        self.assertEqual(row["status"],"withheld")
        self.assertIsNone(row["regressions"])
        self.assertNotIn("patch",row)

    def test_first_clean_patch_survives_failed_retry(self):
        row = self.run_trial([(0,0),None])
        self.assertTrue(row["success"])
        self.assertEqual(row["selected"],0)

    def test_incomplete_or_duplicate(self):
        plan = dict(schedule=[["a","m","keyword"],["a","m","revised"]],calls=2)
        row = dict(key=plan["schedule"][0],plan=engine.sha(plan),calls=[{},{}],
                   success=False,status="invalid")
        self.assertFalse(compare.summary(plan,[row])["complete"])
        with self.assertRaises(ValueError):
            compare.summary(plan,[row,row])
        with self.assertRaises(ValueError):
            compare.summary(plan,[dict(row,success=True)])

    def test_standalone_does_not_replace_good_candidate(self):
        task = dict(issue="add one",sources={"calc.py":self.src["calc.py"].decode()},
                    visible="assert False\n",hidden="assert 1 == 2\n")
        red,green = {"add":"fail","keep":"pass"},{"add":"pass","keep":"pass"}
        answers = [dict(content=json.dumps(dict(self.edit,replacement=line)),model="test",tokens=1)
                   for line in ("    return n+1","    return n+4")]
        with patch.object(command,"execute",side_effect=[red,green,{"add":"pass","keep":"fail"},red,green]), \
                patch.object(engine.agent,"query",side_effect=answers), \
                patch.object(engine.agent,"windows",return_value=(self.shown,"")) as windows:
            row,diff = command.solve(None,task,compare.study.MODELS[0],approved=True)
        self.assertEqual(row["status"],"review")
        self.assertIn("return n+1",diff)
        self.assertTrue(all(call.args[-1]=="essentials" for call in windows.call_args_list))


if __name__=="__main__":
    unittest.main()
