"""Disposable projects only. No live client, provider or account required."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import integrate as app


@pytest.fixture
def project(tmp_path, monkeypatch):
    home = tmp_path / "isolated"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(app.shutil, "which", lambda name: None)
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home / "prefs.json"))
    folder = tmp_path / "new project"
    folder.mkdir()
    return folder


@pytest.fixture
def run(project, capsys):
    def invoke(*args, apply=True, blocked=False):
        cmd = ["--project", str(project), *args]
        if apply:
            cmd.extend(["--apply", "--yes"])
        code = app.main(cmd)
        result = json.loads(capsys.readouterr().out)
        assert code == (2 if blocked else 0), result
        return result
    return invoke


def test_preview_and_invalid_selections(project, run):
    report = run("--all", apply=False)
    assert report["status"] == "DRY-RUN" and len(report["selected"]) == 37
    assert report["manual_attach"] == ["generic"]
    assert len(report["other_components"]) == 15
    assert not list(project.iterdir()) and not list(Path.home().iterdir())
    for args in [(), ("--all", "--part", "icm"), ("--part", "ontology"),
                 ("--profile", "unknown"), ("--all", "--apply")]:
        run(*args, apply=False, blocked=True)
    assert not list(project.iterdir())


@pytest.mark.parametrize("host", list(app.HOSTS))
def test_each_host(project, run, host):
    (Path.home() / app.HOSTS[host][1]).mkdir(parents=True)
    result = run("--part", "memory-digest")
    assert result["hosts"] == [host]
    assert not result["core"]
    assert len(result["changed_files"]) == 1
    folder = Path(result["pack_folder"])
    assert json.loads((folder / "selection.json").read_bytes())["parts"] == ["memoryweaver", "memory-digest"]
    assert not (folder / "installer").exists()
    run("--verify", apply=False)
    (folder / "START.md").write_bytes(b"changed")
    run("--verify", apply=False, blocked=True)


def test_modular_lifecycle(project, run):
    file = project / "AGENTS.md"
    original = b"\xef\xbb\xbf# Keep me\r\n"
    file.write_bytes(original)
    result = run("--harness", "codex", "--profile", "foundation")
    assert Path(result["backup"]).is_file()
    first = file.read_bytes()
    assert first.startswith(original) and b"memoryweaver" not in first
    assert run("--profile", "foundation")["result"] == "unchanged"
    run("--part", "marm", "--part", "icm")
    assert b"marm [auto]" in file.read_bytes()
    run("--rollback")
    assert file.read_bytes() == first
    run("--profile", "reasoning")
    run("--part", "reasoning-shapes", "--mode", "watch")
    assert "reasoning-shapes [watch]" in file.read_text()
    run("--profile", "reasoning", "--mode", "off")
    assert "reasoning-shapes" not in file.read_text()
    run("--profile", "reasoning", "--remove")
    assert file.read_bytes() == first
    run("--detach")
    assert file.read_bytes() == original
    run("--rollback")
    assert file.read_bytes() == first


def test_host_override_and_shared_off(project, run):
    (project / "AGENTS.override.md").write_text("# Existing")
    (Path.home() / "prefs.json").write_text(json.dumps(
        {"version": 1, "modes": {"codex": {"icm": "off"}}}))
    report = run("--harness", "codex", "--harness", "hermes", "--part", "icm")
    assert report["guidance"]["AGENTS.override.md"]["icm"] == "off"
    assert report["guidance"]["AGENTS.md"]["icm"] == "auto"
    run("--detach")
    assert not (project / "AGENTS.md").exists()
    assert (project / "AGENTS.override.md").read_text() == "# Existing"


def test_keeps_user_edits_and_refuses_conflict(project, run):
    file = project / "STARLOTUS.md"
    run("--part", "marm")
    file.write_bytes(file.read_bytes() + b"my edits")
    run("--detach")
    assert file.read_bytes() == b"my edits"
    run("--part", "marm")
    edited = file.read_bytes().replace(b"[auto]", b"[manual]")
    file.write_bytes(edited)
    run("--detach", blocked=True)
    run("--verify", apply=False, blocked=True)
    assert file.read_bytes() == edited


def test_partial_write_recovers(project, run, monkeypatch):
    first = project / "AGENTS.md"
    first.write_bytes(b"original")
    real = app.replace

    def fail_second(path, before, after):
        if path.name == "CLAUDE.md":
            raise OSError("simulated failure")
        real(path, before, after)
    monkeypatch.setattr(app, "replace", fail_second)
    run("--harness", "claude-code", "--harness", "codex", "--part", "icm", blocked=True)
    assert first.read_bytes() == b"original"
    assert not (project / "CLAUDE.md").exists()
    assert not list(Path.home().rglob("project.json"))


def test_linked_target_blocked(project, run):
    target = Path.home() / "elsewhere"
    target.write_text("preserve")
    (project / "AGENTS.md").hardlink_to(target)
    run("--part", "icm", "--harness", "codex", blocked=True)
    assert target.read_text() == "preserve"


def test_all_stage_failure_leaves_instructions_alone(project, run, monkeypatch):
    def fail(*args):
        raise ValueError("core unavailable")
    monkeypatch.setattr(app, "kit", fail)
    run("--all", blocked=True)
    assert not list(project.iterdir())


def test_replace_scope_and_defaults(project, run):
    (project / "AGENTS.md").write_text("Keep")
    run("--profile", "foundation")
    result = run("--only", "--part", "icm")
    assert result["hosts"] == ["agents"]
    assert result["selected"] == ["icm"] and not result["core"]
    assert result["guidance_check"]["AGENTS.md"] in (project / "AGENTS.md").read_text()
    run("--part", "icm", "--mode", "off")
    assert "icm [auto]" not in (project / "AGENTS.md").read_text()
    run("--part", "icm", "--mode", "reset")
    assert "icm [auto]" in (project / "AGENTS.md").read_text()


def test_reconnect_keeps_custom_descriptor(project, run, monkeypatch):
    calls = []

    def fake(action, *args):
        calls.append(action)
        core = Path(args[1])
        if action == "install":
            (core / "connections").mkdir(parents=True)
        if action == "connect":
            (core / "connections/codex.json").write_text('{"harness":"codex"}')
    monkeypatch.setattr(app, "kit", fake)
    result = run("--all", "--harness", "codex")
    descriptor = Path(result["core"]) / "connections/codex.json"
    custom = '{"harness":"codex","config_reference":"recipient://local/settings"}'
    descriptor.write_text(custom)
    run("--part", "icm", "--mode", "off")
    assert calls.count("connect") == 1 and descriptor.read_text() == custom
    descriptor.unlink()
    run("--verify", apply=False, blocked=True)


def test_live_operations_guidance_and_offline_probe(project, run):
    report = run("--harness", "generic", "--part", "live-operations")
    assert set(report["integration_checks"]["probes"]) == {"live-operations"}
    assert "live-operations [auto]" in (project / "STARLOTUS.md").read_text()
    off = run("--part", "live-operations", "--mode", "off")
    assert not off["integration_checks"]["probes"]
    run("--detach")
    assert not (project / "STARLOTUS.md").exists()


def test_graph_with_monitor_and_independent_marm(project, run):
    run("--harness", "generic", "--part", "marm", "--part", "live-operations")
    report = run("--part", "knowledge-graph")
    assert set(report["integration_checks"]["probes"]) == {"knowledge-graph", "marm", "live-operations"}
    file = project / "STARLOTUS.md"
    assert "knowledge-graph [auto]" in file.read_text()
    run("--part", "marm", "--mode", "off")
    assert "knowledge-graph" not in file.read_text()
    run("--part", "marm", "--mode", "reset")
    run("--part", "knowledge-graph", "--mode", "watch")
    assert "knowledge-graph [watch]" in file.read_text()
    run("--part", "knowledge-graph", "--remove")
    assert "knowledge-graph" not in file.read_text()
    assert "marm [auto]" in file.read_text() and "live-operations [auto]" in file.read_text()
    run("--detach")
    assert not file.exists()


def test_provider_pack_install_does_not_enable_workers(project, run):
    run("--harness", "generic", "--part", "live-operations", "--part", "knowledge-graph")
    guide = project / "STARLOTUS.md"
    original = guide.read_bytes()
    report = run("--part", "execution-providers")
    checks = report["integration_checks"]
    assert "execution-providers" in checks["probes"]
    assert checks["hosts"]["generic"]["parts"]["execution-providers"]["connection"] == "host required"
    assert "execution-providers [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "execution-providers", "--mode", mode)
        assert "execution-providers" not in result["integration_checks"]["probes"]
    run("--part", "execution-providers", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()


def test_continuity_mixed_install(project, run):
    run("--harness", "codex", "--harness", "hermes", "--part", "execution-providers",
        "--part", "live-operations", "--part", "knowledge-graph")
    guide = project / "AGENTS.md"
    original = guide.read_bytes()
    result = run("--part", "session-continuity")
    checks = result["integration_checks"]
    assert "session-continuity" in checks["probes"]
    for host in ("codex", "hermes"):
        assert checks["hosts"][host]["parts"]["session-continuity"]["connection"] == "host required"
    assert "session-continuity [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "session-continuity", "--mode", mode)
        assert "session-continuity" not in result["integration_checks"]["probes"]
    run("--part", "session-continuity", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()


def test_profile_mixed_install(project, run):
    run("--harness", "codex", "--harness", "hermes", "--part", "execution-providers",
        "--part", "live-operations", "--part", "knowledge-graph", "--part", "session-continuity")
    guide = project / "AGENTS.md"
    original = guide.read_bytes()
    result = run("--part", "profile-manager")
    checks = result["integration_checks"]
    assert "profile-manager" in checks["probes"]
    for host in ("codex", "hermes"):
        assert checks["hosts"][host]["parts"]["profile-manager"]["connection"] == "host required"
    assert "profile-manager [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "profile-manager", "--mode", mode)
        assert "profile-manager" not in result["integration_checks"]["probes"]
    run("--part", "profile-manager", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()


def test_learning_hooks_mixed_install(project, run):
    run("--harness", "codex", "--harness", "hermes", "--part", "execution-providers",
        "--part", "live-operations", "--part", "knowledge-graph", "--part", "session-continuity",
        "--part", "profile-manager")
    guide = project / "AGENTS.md"
    original = guide.read_bytes()
    result = run("--part", "learning-hooks")
    checks = result["integration_checks"]
    assert "learning-hooks" in checks["probes"]
    for host in ("codex", "hermes"):
        assert checks["hosts"][host]["parts"]["learning-hooks"]["connection"] == "host required"
    assert "learning-hooks [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "learning-hooks", "--mode", mode)
        assert "learning-hooks" not in result["integration_checks"]["probes"]
    run("--part", "learning-hooks", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()


def test_extensions_mixed_install(project, run):
    run("--harness", "codex", "--harness", "hermes", "--part", "execution-providers",
        "--part", "live-operations", "--part", "knowledge-graph", "--part", "session-continuity",
        "--part", "profile-manager", "--part", "learning-hooks")
    guide = project / "AGENTS.md"
    original = guide.read_bytes()
    result = run("--part", "project-extensions")
    assert "project-extensions" in result["integration_checks"]["probes"]
    assert "project-extensions [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "project-extensions", "--mode", mode)
        assert "project-extensions" not in result["integration_checks"]["probes"]
    run("--part", "project-extensions", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()


def test_performance_runtime_mixed_install(project, run):
    run("--harness", "codex", "--harness", "hermes", "--part", "execution-providers",
        "--part", "live-operations", "--part", "knowledge-graph", "--part", "session-continuity",
        "--part", "profile-manager", "--part", "learning-hooks", "--part", "project-extensions")
    guide = project / "AGENTS.md"
    original = guide.read_bytes()
    result = run("--part", "performance-runtime")
    assert "performance-runtime" in result["integration_checks"]["probes"]
    assert "performance-runtime [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "verified-execution", "--mode", mode)
        assert "performance-runtime" not in result["integration_checks"]["probes"]
    run("--part", "verified-execution", "--mode", "reset")
    run("--part", "performance-runtime", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()


def test_inspector_mixed_install(project, run):
    run("--harness", "codex", "--harness", "hermes", "--part", "execution-providers",
        "--part", "live-operations", "--part", "knowledge-graph", "--part", "session-continuity",
        "--part", "profile-manager", "--part", "learning-hooks", "--part", "project-extensions",
        "--part", "performance-runtime")
    guide = project / "AGENTS.md"
    original = guide.read_bytes()
    result = run("--part", "execution-inspector")
    assert "execution-inspector" in result["integration_checks"]["probes"]
    assert "execution-inspector [auto]" in guide.read_text()
    for mode in ("watch", "off"):
        result = run("--part", "execution-inspector", "--mode", mode)
        assert "execution-inspector" not in result["integration_checks"]["probes"]
    run("--part", "execution-inspector", "--remove")
    assert guide.read_bytes() == original
    run("--detach")
    assert not guide.exists()
