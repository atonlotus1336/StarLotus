"""Offline checks for standalone repair. No provider access or host code execution."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

before = sys.path.copy()
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"modules"/"benchmarks"))
import repair_assist as assist
sys.path[:] = before


TASK = dict(issue="increment and decrement integers correctly",
            sources={"up.py":"def increment(n): return n+0\n",
                     "down.py":"def decrement(n): return n-0\n"},
            visible=("from up import increment\nfrom down import decrement\n"
                     "def test_increment(): assert increment(1)==2\n"
                     "def test_decrement(): assert decrement(1)==0\n"
                     "def test_control(): assert callable(increment)\n"),
            hidden=("from up import increment\nfrom down import decrement\n"
                    "def test_boundary(): assert increment(-1)==0 and decrement(-1)==-2\n"
                    "def test_identity(): assert increment(0)+decrement(0)==0\n"))


class TestAssist(unittest.TestCase):
    def test_input_scope(self):
        with patch.object(assist.agent,"query") as query:
            for change in ({"sources":{"../outside.py":"pass\n"}},{"hidden":TASK["visible"]},
                           {"sources":{"tests/a.py":"pass\n"}}):
                with self.assertRaises(ValueError):
                    assist.unpack(dict(TASK,**change))
            with self.assertRaises(ValueError):
                assist.solve(None,TASK,assist.MODELS[0])
            query.assert_not_called()

    def test_repair_and_rejection(self):
        def proposal(model,message):
            self.assertNotIn("test_boundary",message)
            path="down.py" if "return n+1" in message else "up.py"
            edit=dict(path=path,start=1,end=1,replacement=TASK["sources"][path].replace("0","1"))
            return dict(content=json.dumps(edit),model=model,tokens=12)
        for outcome in ("pass","fail"):
            scores=[dict(a="fail",b="fail",c="pass"),dict(a="pass",b="fail",c="pass"),
                    dict(a="pass",b="pass",c="pass"),dict(d="fail",e="pass"),dict(d=outcome,e="pass")]
            with patch.object(assist,"execute",side_effect=scores) as execute, \
                    patch.object(assist.agent,"query",side_effect=proposal):
                result,diff=assist.solve(None,TASK,assist.MODELS[0],approved=True)
                self.assertEqual([call.args[2] for call in execute.call_args_list],
                                 [TASK["visible"]]*3+[TASK["hidden"]]*2)
                if outcome=="pass":
                    self.assertEqual(result["status"],"review")
                    self.assertIn("+++ b/up.py",diff)
                    self.assertIn("+++ b/down.py",diff)
                else:
                    self.assertEqual(result["status"],"rejected")
                    self.assertIsNone(diff)

    def test_two_files(self):
        files=assist.unpack(TASK)
        shown={p:{1} for p in files}
        edits=[dict(path=p,start=1,end=1,replacement=v.replace("0","1")) for p,v in TASK["sources"].items()]
        fenced="".join("\x60\x60\x60json\n"+json.dumps(e)+"\n\x60\x60\x60\n" for e in edits)
        for response in (fenced,json.dumps(edits)):
            status,chosen=assist.candidate_for(files,shown,response)
            self.assertEqual(status,"parsed")
            self.assertTrue(all(files[p]!=chosen[p] for p in files))
        for bad in (fenced+"extra",json.dumps(edits*2),json.dumps([edits[0]]*2)):
            self.assertIsNone(assist.candidate_for(files,shown,bad)[1])

    def test_reject_new_calls(self):
        files=assist.unpack(TASK)
        self.assertIsNone(assist.changed(files,("up.py",b"def increment(n): return abs(n)\n")))


if __name__=="__main__":
    unittest.main()
