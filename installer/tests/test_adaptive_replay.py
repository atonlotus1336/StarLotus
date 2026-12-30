"""Offline record integrity. No provider or project installation required."""
from pathlib import Path
import json
import sys

import pytest

before = sys.path[:]
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules/benchmarks"))
import adaptive_levels as runner
sys.path[:] = before


def test_reported_comparisons():
    trials = runner.verify(runner.DEFAULT)
    assert [t["ceiling"] for t in trials] == [3, 1, 3, 3]
    assert [sum(t["arms"][a]["pass"] for t in trials) for a in runner.ARMS] == [10,7,9,10,7,9,9]
    assert [sum(t["arms"][a]["inputs"] for t in trials) for a in runner.ARMS] == [
        5729,6241,6353,6745,6609,6673,6432]


@pytest.mark.parametrize("index,bad", [(2,99), (3,"incorrect"), (6,-1), (8,"fake")])
def test_reject_changes(tmp_path, index, bad):
    rows = runner.DEFAULT.read_text(encoding="utf8").splitlines()
    decision = json.loads(rows[1])
    decision[index] = bad
    path = tmp_path/"changed.jsonl"
    path.write_text(rows[0]+"\n"+json.dumps(decision)+"\n", encoding="utf8")
    with pytest.raises(ValueError, match="Missing or inconsistent"):
        runner.verify(path)
