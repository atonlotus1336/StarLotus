"""Reproduce the published comparisons without models or repository fixtures."""
import importlib.util
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
original_path = sys.path.copy()
try:
    spec = importlib.util.spec_from_file_location("verify_outcomes",
        ROOT / "modules/benchmarks/verify_outcomes.py")
    outcomes = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(outcomes)
finally:
    sys.path[:] = original_path


def test_public_repair_results():
    report = outcomes.verify()
    totals = report["totals"]
    assert sum(row["attempts"] for row in totals.values()) == 3000
    assert [totals["initial/"+a]["passed"] for a in outcomes.ARMS["initial"]] == [0,26,33,36,23,25]
    expected = {"rerun/keyword": (19,10,35,149,229,95),
                "rerun/essentials": (37,19,50,187,195,73),
                "rerun/revised": (28,15,3,161,141,46),
                "followup/retry": (36,19,4,164,146,47)}
    for label, values in expected.items():
        item = totals[label]
        assert (item["passed"], item["issues"], item["regressions"], item["graded"],
                item["invalid_replies"], item["outcomes"]["invalid"]) == values
    assert totals["followup/retry"]["responses"] == 488
    assert totals["followup/retry"]["calls"]["not_evaluated"] == 9
    assert totals["followup/retry"]["by_model"] == {"gpt-oss":10, "glm":14, "gemma":12}
    primary = report["contrasts"]["rerun/revised vs rerun/keyword"]
    assert (primary["wins"], primary["losses"]) == (19,10)
    assert primary["interval95"] == pytest.approx([-1/60, .08])
    follow = report["contrasts"]["followup/retry vs rerun/keyword"]
    assert (follow["wins"], follow["losses"]) == (25,8)
    assert follow["interval95"] == pytest.approx([.01, 32/300])
    doc = (ROOT/"docs/REPAIR-RESULTS.md").read_text(encoding="utf8")
    for label, row in totals.items():
        stage, arm = label.split("/")
        name = {"stock":"Initial file windows","keyword":"Keyword","bm25":"BM25",
                "essentials":"Original Essentials","dependency":"Dependency","full":"Full",
                "revised":"Revised Essentials","retry":"Conditional retry"}[arm]
        cells = [name]
        if stage != "initial":
            cells.extend(row["by_model"].values())
        cells.extend([row["passed"], row["issues"]])
        if stage == "rerun":
            cells.append(row["invalid_replies"])
        if stage == "followup":
            cells.append(row["outcomes"]["invalid"])
        cells.append(f'{row["regressions"]} / {row["graded"]}')
        assert "| " + " | ".join(map(str,cells)) + " |" in doc


def test_incomplete_or_duplicate_data():
    text = outcomes.FILE.read_text(encoding="ascii")
    with pytest.raises(ValueError, match="missing"):
        outcomes.parse(text.rsplit("\n",2)[0])
    with pytest.raises(ValueError, match="duplicate"):
        outcomes.parse(text + text.splitlines()[1] + "\n")


def test_inconsistent_and_modified_data(tmp_path):
    text = outcomes.FILE.read_text(encoding="ascii")
    bad = text.splitlines()[0] + "\nrerun,1,glm,revised,success,invalid,invalid\n"
    with pytest.raises(ValueError, match="inconsistent"):
        outcomes.parse(bad)
    copy = tmp_path/"outcomes.csv"
    copy.write_text(text.replace(",success,",",unsolved,",1),encoding="ascii")
    with pytest.raises(ValueError, match="changed"):
        outcomes.verify(copy)
