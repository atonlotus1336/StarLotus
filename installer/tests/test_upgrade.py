"""Offline contracts for opt-in retrieval, immutable migration and repair acceptance."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing

ROOT = Path(__file__).resolve().parents[2]
_path = sys.path.copy()
sys.path[:0] = [str(ROOT/"modules"/p) for p in ("marm","adapters","benchmarks")]
from activity import record, enable, summary
from catalog import catalog, decision
from index import build, Index
from migrate import migrate, LEGACY
# Keep the stand-alone MCP shim from shadowing the optional external SDK.
_previous_mcp = sys.modules.pop("mcp", None)
try:
    from native_server import KnowledgeServer
finally:
    sys.modules.pop("mcp", None)
    if _previous_mcp is not None:
        sys.modules["mcp"] = _previous_mcp
import autonomous
import autonomous_study as study
sys.path[:] = _path


class Upgrade(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.old, self.new = self.root/"old.sqlite", self.root/"new.sqlite"
        data = self.root/"original.md"
        data.write_text("visible evidence for a project",encoding="utf8")
        build(self.old,"Sample",[data])
        with closing(sqlite3.connect(self.old)) as db, db:
            db.execute("UPDATE meta SET schema_id=?", (LEGACY,))
        self.files = {"calc.py":"def add(a,b):\n    return a-b\n",
                      "test_calc.py":"def test_add():\n    assert add(1,2)==3\n"}
        self.extra = self.root/"notes.jsonl"
        self.extra.write_text("".join(json.dumps(x)+"\n" for x in catalog("Sample",self.files)),
                              encoding="utf8")

    def test_migration_and_citations(self):
        previous = self.old.read_bytes()
        result = migrate(self.old,self.new,"Sample",[self.extra])
        self.assertEqual(previous,self.old.read_bytes())
        self.assertEqual(result["preserved"],1)
        index = Index(self.new,"Sample")
        self.assertEqual(index.search("visible")[0]["source"],"original.md")
        self.assertEqual(len(index.path_to("test_calc.test_add",["tests"])),1)
        self.assertEqual(decision(index,"[symbol:calc.add]")["evidence"][0]["id"],"calc.add")
        self.assertEqual(decision(index,"[symbol:calc.ADD]")["evidence"],[])
        self.assertEqual(decision(index,"[no-context] calc.add")["evidence"],[])
        self.assertTrue(any(x["id"]=="test_calc.test_add" for x in
                            decision(index,"calc.add")["evidence"]))

    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            migrate(self.old,self.new,"Wrong")
        with self.assertRaises(sqlite3.IntegrityError):
            migrate(self.old,self.new,"Sample",[self.extra,self.extra])
        self.assertFalse(self.new.exists())
        self.new.write_bytes(b"preserve me")
        with self.assertRaises(ValueError):
            migrate(self.old,self.new,"Sample")
        self.assertEqual(self.new.read_bytes(),b"preserve me")

    def test_usage_opt_in(self):
        env = {"CODEX_THREAD_ID":"example-private-id"}
        folder = self.root/"private"
        self.assertFalse(record(folder,"codex","star_search",True,environ=env))
        self.assertFalse(folder.exists())
        enable(folder)
        for hit in (True,False):
            self.assertTrue(record(folder,"codex","star_search",hit,environ=env))
        self.assertTrue(record(folder,"codex","star_path",True,environ={}))
        self.assertFalse(record(folder,"codex","star_status",True,environ=env))
        self.assertFalse(record(folder,"codex","star_context",True,environ={"STARLOTUS_NO_METRICS":"1"}))
        r = summary(folder)[0]
        self.assertEqual([r[k] for k in ("calls","hits","identified_sessions","unlinked_calls")],[3,2,1,1])
        self.assertNotIn(b"example-private-id",(folder/"daily.sqlite").read_bytes())
        (folder/"enabled").unlink()
        self.assertFalse(record(folder,"codex","star_path",True,environ=env))

    def test_compatible_default(self):
        migrate(self.old,self.new,"Sample",[self.extra])
        s = KnowledgeServer(self.new,"Sample")
        self.assertEqual(len(s.tools()),3)
        s = KnowledgeServer(self.new,"Sample",assist=True)
        self.assertEqual(len(s.tools()),4)
        self.assertEqual(s.invoke("star_search",{"query":"[symbol:calc.add]"})[0]["id"],"calc.add")
        self.assertEqual(s.invoke("star_context",{"query":"[symbol:missing.add]"})["evidence"],[])

    def test_single_block(self):
        def change(line=2,code="return a+b",path="calc.py"):
            return autonomous.repair({"calc.py":self.files["calc.py"].encode()}, {"calc.py":{2}},
                json.dumps(dict(path=path, start=line,end=line,replacement=code)))
        self.assertEqual(change()[1],b"def add(a,b):\n    return a+b\n")
        self.assertEqual(change(line=1),"invalid")
        self.assertEqual(change(code="import sys"),"restricted")
        self.assertEqual(change(path="../elsewhere.py"),"invalid")
        self.assertEqual(change(code="return +"),"invalid")

    def test_pairing(self):
        case = dict(fix="one",inputs="abc",reference="xyz",before={"a":"fail","b":"pass"})
        with self.assertRaises(ValueError):
            study.freeze([case],"holdout")
        with self.assertRaises(ValueError):
            study.freeze([case],"pilot",used=["one"])
        plan = study.freeze([case],"pilot",study.MODELS[:1])
        self.assertEqual(len(plan["schedule"]),6)
        rows = [dict(key=k,plan=study.sha(plan),success=False,status="invalid",tokens=0,
                     seconds=0,regressions=None) for k in plan["schedule"]]
        self.assertFalse(study.report(plan,rows[:-1])["complete"])
        self.assertEqual(study.report(plan,rows)["primary"]["wins"],0)
        with self.assertRaises(ValueError):
            study.report(plan,rows+rows[:1])


if __name__=="__main__":
    unittest.main()
