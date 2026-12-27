from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[2]
guides = runpy.run_path(str(ROOT / "tools/check-public-guides.py"))
report = runpy.run_path(str(ROOT / "tools/host-coverage.py"))["report"]


def test_runner_disappearance_breaks_guides(tmp_path):
    assert guides["check"](ROOT) == []
    for name in guides["GUIDES"]:
        page = tmp_path / name
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("modules/benchmarks/repair_trial.py", encoding="utf8")
    runner = tmp_path / "modules/benchmarks/repair_trial.py"
    runner.parent.mkdir(parents=True)
    runner.touch()
    assert not guides["check"](tmp_path)
    runner.unlink()
    assert any("repair_trial.py" in e for e in guides["check"](tmp_path))


def test_contract_success_does_not_promote_skipped_host(tmp_path):
    xml = tmp_path / "tests.xml"
    assert report(xml, "success")["tests"] == 0
    xml.write_text("""<testsuite>
      <testcase classname="installer.tests.test_local_integrations" name="test_codex_app_server">
        <skipped message="no executable"/>
      </testcase>
      <testcase classname="test_local_integrations" name="test_hermes_registry[hermes]"/>
      <testcase classname="test_misc" name="another"><failure>private log</failure></testcase>
    </testsuite>""", encoding="utf8")
    result = report(xml, "success")
    assert result["counts"] == {"failed": 1, "passed": 1, "skipped": 1, "error": 0}
    assert result["skipped"] == {"no executable": 1}
    assert result["hosts"]["codex"]["runtime"] == "host unavailable/skipped"
    assert result["hosts"]["hermes"]["runtime"] == "live host passed"
    assert result["hosts"]["moa"]["runtime"] == "host unavailable/skipped"
    assert "private log" not in str(result)
