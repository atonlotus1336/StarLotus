"""Check trial behavior, per-query isolation and paired API repair scoring."""
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/benchmarks"))
import retrieval_study as study
from embeddings import lsa_batch_scores, lsa_scores


def test_extracted_trial(tmp_path):
    archive = tmp_path / "kit.zip"
    subprocess.run([sys.executable, "-I", "-B", str(ROOT / "installer/kit.py"), "bundle",
                    "--essentials", "--apply", "--yes", "--output", str(archive)], check=True)
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(tmp_path)
    root = tmp_path / "StarLotus"
    cmd = [sys.executable, "-I", "-S", "-B", "installer/lib/trial.py"]
    result = subprocess.run(cmd, cwd=root, check=True, capture_output=True)
    report = json.loads(result.stdout)
    assert report["status"] == "PASS" and len(report["passed"]) == 5
    source = root / "modules/marm/example.json"
    source.write_bytes(source.read_bytes().replace(b"spreadsheets", b"notebooks"))
    failure = subprocess.run(cmd, cwd=root, capture_output=True)
    assert failure.returncode == 1 and json.loads(failure.stdout)["step"] == "search and verify citation"
    assert str(root) not in failure.stdout.decode()


def test_batch_scope_and_limits():
    np = pytest.importorskip("numpy")
    docs = ["red car", "car sedan", "red balloon", "red sedan"]
    batch = lsa_batch_scores(["car", "unseen", "sedan"], docs)
    np.testing.assert_allclose(batch[0], lsa_scores("car", docs))
    np.testing.assert_allclose(batch[2], lsa_scores("sedan", docs))
    assert batch[1] == [0] * 4
    assert lsa_batch_scores(["car"], []) == [[]]
    assert lsa_batch_scores([], docs) == []
    assert lsa_batch_scores(["car"], [""]) == [[0]]
    with pytest.raises(ValueError):
        lsa_batch_scores(["car"] * 257, docs)
    with pytest.raises(ValueError):
        lsa_batch_scores(["car"], docs * 257)


def test_first_matching_example_is_final():
    answer = study.repair(["unknown", "lower", "fold"], {"lower": str.lower, "fold": str.casefold},
                          ("A", "a"), [("ß", "ss")])
    assert answer["selected"] == "lower" and not answer["solved"]
    assert not study.passes(lambda _: 1, [(None, True)])


def test_api_run():
    pytest.importorskip("numpy")
    result = study.study()
    assert 400 < result["records"] <= 1024
    assert len({row["task"] for row in result["rows"]}) == result["tasks"] == 30
    for arm, summary in result["totals"].items():
        for metric in ("hit", "solved"):
            assert summary[metric] == sum(row[arm][metric] for row in result["rows"])
        assert all(len(row[arm]["top"]) <= 3 for row in result["rows"])
    reference = json.loads((ROOT / "modules/benchmarks/api_results.json").read_bytes())
    if result["corpus_sha256"] == reference["corpus_sha256"]:
        for arm in ("keyword", "filtered", "bm25"):
            assert result["totals"][arm] == reference["totals"][arm]
