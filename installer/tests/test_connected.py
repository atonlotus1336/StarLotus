"""Public behavior of connected packs, using disposable user homes and files."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import integrate


def module(path):
    spec = importlib.util.spec_from_file_location("test_" + Path(path).stem, ROOT / "modules" / path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = obj
    spec.loader.exec_module(obj)
    return obj


desk = module("project-review/desk.py")
bridge = module("project-review/hermes_panel.py")
worker = module("verified-execution/worker.py")
ops = module("topology/operations.py")
connect = module("marm/connect.py")
from validators import DEFAULT, Registry


@pytest.fixture
def sample(tmp_path, monkeypatch):
    root = tmp_path / "work"
    root.mkdir()
    monkeypatch.setattr(desk, "STATE", tmp_path / "private")
    draft, rules = desk.fixture(root)
    policy, request = tmp_path / "rules.json", tmp_path / "request.json"
    policy.write_text(json.dumps(rules))
    request.write_text(json.dumps(draft))
    return root, request, policy


def test_cancel_apply_stale_undo(sample):
    root, request, policy = sample
    file = root / "note.txt"
    original = file.read_bytes()
    key = desk.submit(*sample)
    yes = lambda *a: True
    assert desk.decide(root, key, policy, "apply", lambda *a: False) == "Cancelled"
    assert file.read_bytes() == original
    with pytest.raises(ValueError):
        desk.submit(*sample)
    desk.decide(root, key, policy, "apply", yes)
    result = file.read_bytes()
    assert result == b"Status: ready\n"
    file.write_bytes(b"other")
    with pytest.raises(ValueError):
        desk.decide(root, key, policy, "undo", yes)
    file.write_bytes(result)
    desk.decide(root, key, policy, "undo", yes)
    assert file.read_bytes() == original and desk.status(root, key) == "restored"


@pytest.mark.parametrize("field", ["file", "rules", "request", "dismiss"])
def test_stale_decision(sample, field):
    root, request, policy = sample
    key = desk.submit(*sample)
    if field == "file":
        (root / "note.txt").write_text("another revision")
    elif field == "rules":
        policy.write_text(json.dumps(dict(file="note.txt", required=["ready"], forbidden=[])))
    elif field == "request":
        draft = desk.load(request)
        (desk.directory(root) / (key + ".json")).write_text(json.dumps(dict(draft, after="ready now")))
    else:
        desk.decide(root, key, policy, "dismiss", lambda *a: True)
    with pytest.raises(ValueError):
        desk.decide(root, key, policy, "apply", lambda *a: True)
    assert not (desk.STATE / key).exists()


def test_no_project_disclosure_or_decision_route(sample, tmp_path):
    plugin = bridge.stage(sample[0], tmp_path / "staged")
    api = (plugin / "dashboard/plugin_api.py").read_text(encoding="utf-8")
    compile(api, "plugin_api.py", "exec")
    assert str(sample[0]) not in api and desk.directory(sample[0]).name in api
    assert "_require_token(request)" in api and api.count("@router.") == 1 and "@router.get" in api
    with pytest.raises(FileExistsError):
        bridge.stage(sample[0], tmp_path / "staged")
    with pytest.raises(ValueError):
        bridge.stage(sample[0], sample[0] / "staged")


def test_index_refresh_is_scoped(sample):
    root = sample[0]
    doc = root / "guide.md"
    doc.write_text("One decision\n@link Fern | uses | Import\n@link Import | owner | QA")
    lib = connect.Library(root, "Fern", [doc.name])
    assert lib.ask("decision")["evidence"][0]["source"] == "guide.md line 1"
    assert lib.ask("draft")["status"] == "no_match"
    assert lib.ask("owner", start="Fern", predicates=["uses", "owner"])["status"] == "ok"
    doc.write_text("New owner")
    assert lib.ask("decision")["status"] == "no_match"
    doc.unlink()
    assert lib.ask("anything", mode="off")["evidence"] == []
    with pytest.raises(FileNotFoundError):
        lib.ask("New")
    with pytest.raises(ValueError):
        connect.Library(root, "Fern", ["../file.md"])


@pytest.mark.parametrize("rule,good,bad", [
    ({"python": {}}, b"x = 1", b"x = "),
    ({"fields": {"x": [0, 10]}}, b'{"x":0}', b'{"x":11}'),
    ({"fields": {"x": [0, 10]}}, b'{"x":1}', b'{"x":true}'),
    ({"labels": {}}, b"label intro:\n    jump intro", b"label intro:\n    jump missing"),
])
def test_validation(rule, good, bad):
    DEFAULT.validate(good, rule)
    with pytest.raises(ValueError):
        DEFAULT.validate(bad, rule)


def test_custom_rules():
    checks = Registry()
    checks.register("heading", lambda data, params: data.startswith(b"# "))
    checks.validate(b"# Hello", {"heading": {}})
    for rule in ("heading", "missing"):
        with pytest.raises(ValueError):
            checks.validate(b"Hello", {rule: {}})
    with pytest.raises(ValueError):
        checks.register("heading", lambda *a: True)


def test_worker_process(sample):
    root, request, policy = sample
    draft = desk.load(request)
    bad = dict(draft, after="wrong")
    lines = [[bad], [bad, draft], [draft] * 4, [draft]]
    result = subprocess.run([sys.executable, "-IB", worker.__file__, str(root), str(policy), "--jobs", "3"],
                            input="".join(json.dumps(row) + "\n" for row in lines),
                            capture_output=True, text=True, timeout=12, check=True)
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    assert [r["status"] for r in rows] == ["rejected", "verified", "blocked"]
    assert rows[1]["job"] == 2 and rows[1]["selected"] == 1
    assert (root / "note.txt").read_bytes() == b"Status: draft\n"


def test_worker_refuses_changed_rules(sample):
    root, request, policy = sample
    proc = worker.Worker(root, policy)
    policy.write_text("{}")
    with pytest.raises(ValueError):
        proc.run([desk.load(request)])


def test_integration_and_dashboard(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home / "modes.json"))
    project = tmp_path / "sample"
    project.mkdir()

    def run(*args, blocked=False):
        code = integrate.main(["--project", str(project), *args])
        report = json.loads(capsys.readouterr().out)
        assert code == (2 if blocked else 0), report
        return report

    hosts = [*integrate.HOSTS, "generic"]
    options = [x for h in hosts for x in ("--harness", h)]
    select = [x for key in ("marm", "project-review", "topology", "verified-execution")
              for x in ("--part", key)]
    report = run(*options, *select, "--apply", "--yes")
    checks = report["integration_checks"]
    assert set(checks["hosts"]) == set(hosts) and len(checks["probes"]) == 4
    for entry in checks["hosts"].values():
        assert not entry["guidance_observed"]
        assert all(v["result"] == "self-test passed" for v in entry["parts"].values())
    code = report["guidance_check"]["AGENTS.md"]
    run("--verify", "--observed", "codex=wrong", blocked=True)
    result = run("--verify", "--observed", "codex=" + code)
    assert result["integration_checks"]["hosts"]["codex"]["guidance_observed"]
    assert not result["integration_checks"]["hosts"]["hermes"]["guidance_observed"]
    assert result["live_host"] == "unverified"
    assert "guidance observed" in ops.render([report, result])
    result["integration_checks"]["time"] = "<script>"
    assert "<script>" not in ops.render([result])
    assert "No verified selection" in ops.render([result, {"status": "BLOCKED"}])
    for mode in ("off", "watch"):
        result = run("--part", "marm", "--mode", mode, "--apply", "--yes")
        assert "marm" not in result["integration_checks"]["probes"]
    refreshed = run("--part", "marm", "--mode", "reset", "--apply", "--yes")
    assert "marm" in refreshed["integration_checks"]["probes"]
    script = Path(report["pack_folder"]) / "modules/marm/connect.py"
    script.write_text("raise SystemExit(0)")
    run("--verify", blocked=True)

def test_bounded_feedback(sample):
    root, request, policy = sample
    w = worker.Worker(root, policy)
    change = dict(desk.load(request), after="pending")
    result = w.repair(change, lambda text, errors: "ready" if errors else text)
    assert result["corrections"] == 1 and result["draft"]["after"] == "ready"
    result = w.repair(change, lambda text, errors: "wrong")
    assert result["status"] == "rejected" and len(result["errors"]) == 3
    assert (root / "note.txt").read_bytes() == b"Status: draft\n"
