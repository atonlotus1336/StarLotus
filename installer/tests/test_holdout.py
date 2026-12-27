"""Offline unit checks. Never contact a model or execute a proposed patch."""
import json
from pathlib import Path
import sys
import unittest

BENCH = Path(__file__).resolve().parents[2] / "modules" / "benchmarks"
sys.path.insert(0, str(BENCH))
import holdout_score as score


class HoldoutTests(unittest.TestCase):
    def test_exact_acceptance(self):
        before = dict(target="fail", control="pass", optional="skip")
        after = dict(before, target="pass")
        self.assertEqual(score.classify(before, after)["status"], "success")
        self.assertEqual(score.classify(before, before)["status"], "unsolved")
        for missing in (None, {}, {"control": "pass"}, dict(after, extra="pass")):
            self.assertEqual(score.classify(before, missing)["status"], "unscored")
        for status in ["skip", "fail"]:
            self.assertEqual(score.classify(before, dict(after, control=status))["regressions"], 1)
        self.assertNotEqual(score.classify(before, dict(after, target="skip"))["status"], "success")

    def test_single_edit(self):
        path = "src/sample.py"
        files = {path: b"def example():\n    return 0\n"}
        labels = {1: (path, 1)}

        def attempt(n, code):
            return score.proposal(files, labels, json.dumps(dict(line=n, replacement=code)))

        for k in (True, "1", -1, 2):
            self.assertEqual(attempt(k, "return 2"), "invalid")
        self.assertEqual(attempt(1, "return 2"), (path, b"def example():\n    return 2\n"))
        self.assertEqual(attempt(1, "return 0"), "unchanged")
        self.assertEqual(attempt(1, "return 1 +"), "invalid")
        self.assertEqual(attempt(1, "import pathlib"), "restricted")
        self.assertEqual(attempt(1, "f()"), "restricted")
        self.assertEqual(attempt(1, "a\nb\nc\nd"), "invalid")

    def test_blind_prompt(self):
        chunks = {"a": ("src/a.py", 0, ["return 1"]), "b": ("src/b.py", 40, ["return 0"])}
        prompt, labels = score.runner.prompt("Fix behavior", chunks, ["b"])
        self.assertEqual(labels, {1: ("src/b.py", 40)})
        self.assertNotIn("a.py", prompt)
        self.assertNotIn("keyword", prompt)
        self.assertNotIn("indexed", prompt)

    def test_ledger(self):
        report = json.loads((BENCH / "holdout_results.json").read_text(encoding="utf8"))
        rows = report["cases"]
        self.assertEqual(len(rows), report["plan"]["tasks"])
        self.assertEqual(len({r["fix"] for r in rows}), 32)
        self.assertEqual(len({r["repo"] for r in rows}), 5)
        self.assertEqual(report["counts"], score.summary(rows))
        self.assertEqual(score.digest(Path(score.runner.__file__).read_bytes()), report["plan"]["runner"])
        for row in rows:
            self.assertGreater(row["baseline"]["fail"], 0)
            self.assertGreater(row["baseline"]["pass"], 0)
            for key in ("keyword", "indexed"):
                result = row[key]
                self.assertRegex(result["prompt"], "^[0-9a-f]{64}$")
                if result["status"] == "success":
                    self.assertEqual(result["regressions"], 0)
                    self.assertEqual(result["fixed"], row["baseline"]["fail"])


if __name__ == "__main__":
    unittest.main()
