"""Coverage, negative controls and replay checks for the portable catalog."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib import demo_cases as demo


def test_every_part_has_one_route_and_a_guide():
    rows = demo.parts.catalog()["parts"]
    routes = [*demo.SCRIPTS, *demo.FIXTURES, *demo.TESTS, *demo.MANUAL, *demo.UNAVAILABLE]
    assert sorted(routes) == sorted(p["id"] for p in rows)
    assert set(demo.SCOPE) == set(demo.SCRIPTS) | set(demo.TESTS)
    for p in rows:
        assert (ROOT / p["card"]).is_file() and p["acceptance"]
        if p["id"] in demo.SCRIPTS:
            name = "modules/" + demo.SCRIPTS[p["id"]].split()[0]
            assert (ROOT / name).is_file()
            if p["pack_files"]:
                assert name in p["pack_files"]


def test_guides_and_external_services_cannot_claim_success(tmp_path, monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("attempted process launch")
    monkeypatch.setattr(demo.subprocess, "run", unexpected)
    report = tmp_path / "result.json"
    assert demo.main(["constitution", "ontology", "rag-orchestrator", "herdr",
                      "--report", str(report)]) == 2
    data = json.loads(report.read_bytes())
    assert data["totals"] == {"manual": 1, "external": 2, "design": 1, "local-pass": 0, "failed": 0}
    assert not any(p["host_verified"] for p in data["parts"])
    assert len(data["parts"][0]["pack_sha256"]) == 64


def test_unknown_selection_and_overwrite_fail_before_running(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "demonstrate", lambda *args: pytest.fail("unexpected demo"))
    occupied = tmp_path / "evidence.json"
    occupied.write_bytes(b"keep")
    for args in [[], ["--all", "marm"], ["marm", "unknown"], ["marm", "--report", str(occupied)]]:
        with pytest.raises(SystemExit):
            demo.main(args)
    assert occupied.read_bytes() == b"keep"


def test_fresh_archives_and_receipt_privacy(tmp_path, monkeypatch):
    marker = "only-on-this-host-example"
    monkeypatch.setenv("EXAMPLE_PRIVATE_SETTING", marker)
    assert marker not in demo.environment(tmp_path).values()
    output = tmp_path / "results.json"
    args = ["memoryweaver", "memory-digest", "marm", "recipe-miner", "practice-loop",
            "adaptive-communication", "marm", "--report", str(output)]
    assert demo.main(args) == 0
    text = output.read_text(encoding="utf8")
    data = json.loads(text)
    assert data["totals"]["local-pass"] == 6
    assert all(p["scope"] == "pack" and len(p["pack_sha256"]) == 64 for p in data["parts"])
    assert str(tmp_path) not in text and marker not in text


def test_failure_is_visible_and_later_parts_still_run(tmp_path, monkeypatch):
    def fail(*args, **kwargs):
        raise subprocess.TimeoutExpired("hidden-location", 1)
    monkeypatch.setattr(demo.subprocess, "run", fail)
    target = tmp_path / "result.json"
    assert demo.main(["marm", "icm", "--report", str(target)]) == 1
    data = json.loads(target.read_bytes())
    assert [p["status"] for p in data["parts"]] == ["failed", "manual"]
    assert "hidden-location" not in target.read_text()


def test_package_hash_error_fails_before_execution(tmp_path, monkeypatch):
    data = demo.parts.catalog()
    part = next(p for p in data["parts"] if p["id"] == "marm")
    data["sha256"]["modules/marm/marm.py"] = "0" * 64
    monkeypatch.setattr(demo.subprocess, "run", lambda *a, **k: pytest.fail("ran modified code"))
    assert demo.demonstrate(data, part)["status"] == "failed"


@pytest.mark.parametrize("case", ["", "<testcase><skipped/></testcase>",
                                  "<testcase><failure/></testcase>", "<testcase><error/></testcase>"])
def test_exit_zero_without_executed_checks_is_insufficient(tmp_path, case):
    (tmp_path / "results.xml").write_text(f"<testsuite>{case}</testsuite>")
    with pytest.raises(ValueError):
        demo.check_output("goalposts", subprocess.CompletedProcess([], 0), tmp_path)


@pytest.mark.parametrize("key, output", [("messaging", b'{"cases": 2, "failures": ["denial"]}'),
                                         ("guards", b"0 passed, 0 failed"), ("marm", b""),
                                         ("reply-register", b"OK"), ("learning-hooks", b"usage: ...")])
def test_bad_success_markers(tmp_path, key, output):
    with pytest.raises(ValueError):
        demo.check_output(key, subprocess.CompletedProcess([], 0, output, b""), tmp_path)
