from __future__ import annotations

import ast
import copy
from datetime import datetime, timezone
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from maintainer_inputs import require_input


ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "modules/additive-parallel"
CONFORMANCE = ROOT / "modules/conformance-kit/verify-additive-parallel.py"


def test_orca_public_error_reads_error_once():
    # The portable projection has no host job ledger. Inspect the helper
    # without importing the private execution runtime.
    tree = ast.parse((MODULE / "prime_bridge/orca_execution.py").read_bytes())
    helper = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "_public_error")
    reads = [node for node in ast.walk(helper) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
             and node.args and isinstance(node.args[0], ast.Constant)
             and node.args[0].value == "error"]
    assert len(reads) == 1


def load_feature():
    spec = importlib.util.spec_from_file_location("additive_parallel", MODULE / "verify-additive-parallel.py")
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_shipped_profile_is_inactive_and_provider_free():
    feature = load_feature()
    profile = json.loads((MODULE / "additive-parallel.profile.json").read_text(encoding="utf-8"))
    feature.validate_profile(profile, shipped=True)
    assert profile["feature_state"] == profile["core_activation_state"] == "inactive"
    assert feature.verify() == []


def test_mutating_orca_and_parallel_limit_profiles_fail_closed():
    feature = load_feature()
    profile = json.loads((MODULE / "additive-parallel.profile.json").read_text(encoding="utf-8"))
    for mutate in (
        lambda value: value["limits"].update(max_concurrent_children=3),
        lambda value: value["prohibited_capabilities"].update(file_writes=True),
        lambda value: value["orca"].update(may_complete_canonical_job=True),
    ):
        candidate = json.loads(json.dumps(profile))
        mutate(candidate)
        try:
            feature.validate_profile(candidate, shipped=True)
        except feature.ProfileError:
            continue
        raise AssertionError("unsafe profile was accepted")


def test_feature_conformance_is_provider_free():
    process = subprocess.run([sys.executable, str(CONFORMANCE)], cwd=ROOT, text=True, capture_output=True, check=False)
    assert process.returncode == 0, process.stdout + process.stderr
    assert "provider_calls=0" in process.stdout


def test_module_manifest_registers_optional_inactive_feature():
    manifest = json.loads((ROOT / "installer/modules/module-manifest.json").read_text(encoding="utf-8"))
    entry = next(row for row in manifest["modules"] if row["id"] == "additive-parallel-observation")
    assert entry["required"] is False
    assert entry["source"] == "modules/additive-parallel"


def test_adaptive_v2_is_inactive_and_matches_canonical_source():
    root = Path(os.environ.get("STARLOTUS_SOURCE_WORKSPACE", ROOT.parent))
    for name in ("hermes-agent-self-evolution", "governed-executor-runtime"):
        require_input(root / name, workspace=True)
    check_adaptive("--source-workspace", str(root))


def test_portable_adaptive_v2_is_inactive():
    check_adaptive()


def check_adaptive(*options):
    verifier = MODULE / "verify-adaptive-v2.py"
    result = subprocess.run(
        [sys.executable, str(verifier), *options, "--json"],
        cwd=ROOT, text=True, capture_output=True, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    receipt = json.loads(result.stdout)
    assert receipt == {"activation_changes": 0, "failures": [], "provider_calls": 0, "provider_tokens": 0, "status": "PASS"}


def test_adaptive_v2_stage_and_rollback_preserve_local_files(tmp_path):
    manager_path = MODULE / "manage-adaptive-v2.py"
    spec = importlib.util.spec_from_file_location("adaptive_manager", manager_path)
    manager = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(manager)
    target, backups = tmp_path / "module", tmp_path / "data" / "backups"
    target.mkdir(parents=True)
    local = target / "recipient-activation.json"
    local.write_text('{"state":"review"}\n', encoding="utf-8")
    prior = target / "README.md"
    prior.write_bytes(b"recipient prior bytes\n")
    preview = manager.stage(target, backups, apply=False, yes=False)
    assert preview["status"] == "DRY-RUN" and prior.read_bytes() == b"recipient prior bytes\n"
    staged = manager.stage(target, backups, apply=True, yes=True)
    assert staged["status"] == "PASS" and staged["feature_state"] == "inactive"
    assert {"adaptive-switch.py", "adaptive_switch.py"} <= set(manager.MANAGED_FILES)
    for switch_file in ("adaptive-switch.py", "adaptive_switch.py"):
        assert (target / switch_file).read_bytes() == (MODULE / switch_file).read_bytes()
    assert local.read_text(encoding="utf-8") == '{"state":"review"}\n'
    prior.write_bytes(b"recipient upgrade bytes\n")
    upgraded = manager.stage(target, backups, apply=True, yes=True)
    assert upgraded["status"] == "PASS" and prior.read_bytes() == (MODULE / "README.md").read_bytes()
    assert manager.rollback(
        target, backups, upgraded["snapshot"], apply=True, yes=True,
    )["status"] == "PASS"
    assert prior.read_bytes() == b"recipient upgrade bytes\n"
    restored = manager.rollback(target, backups, staged["snapshot"], apply=True, yes=True)
    assert restored["status"] == "PASS"
    assert prior.read_bytes() == b"recipient prior bytes\n"
    assert local.read_text(encoding="utf-8") == '{"state":"review"}\n'
    uninstall_backups = tmp_path / "data" / "uninstall-backups"
    restaged = manager.stage(
        target, tmp_path / "data" / "restage-backups", apply=True, yes=True)
    assert restaged["status"] == "PASS"
    assert manager.uninstall(
        target, uninstall_backups, apply=False, yes=False)["status"] == "DRY-RUN"
    removed = manager.uninstall(
        target, uninstall_backups, apply=True, yes=True)
    assert removed["status"] == "PASS"
    assert not any((target / name).exists() for name in manager.MANAGED_FILES)
    assert local.read_text(encoding="utf-8") == '{"state":"review"}\n'
    assert manager.rollback(
        target, uninstall_backups, removed["snapshot"], apply=True, yes=True,
    )["status"] == "PASS"
    assert all((target / name).is_file() for name in manager.MANAGED_FILES)


def test_adaptive_v2_rejects_authority_and_equal_method_diversity():
    spec = importlib.util.spec_from_file_location("adaptive_contract", MODULE / "adaptive_v2.py")
    adaptive = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(adaptive)
    catalog = adaptive.load_json(MODULE / "adaptive-v2.catalog.json")
    assert adaptive.method_distance(catalog, "game_theorist", "psychoanalyst") == 0
    adapter = adaptive.load_json(MODULE / "adaptive-v2.adapter.example.json")
    assert all(value is False for value in adapter["authority"].values())


def _load_adaptive_v2():
    spec = importlib.util.spec_from_file_location("adaptive_contract_final", MODULE / "adaptive_v2.py")
    adaptive = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(adaptive)
    return adaptive


def _facts(**overrides):
    value = {
        "ready_count": 9, "running_count": 0, "host_capacity": 12,
        "parent_reserve": 0, "reviewer_reserve": 0, "verified_streak": 0,
        "adverse_streak": 0, "backlog_count": 9, "cooldown_until": None,
        "trusted_feedback_sha256": "0" * 64, "lineage_sha256": "0" * 64,
        "candidate_canary_authorized": False,
    }
    value.update(overrides)
    return value


def _packet(root, node="a", **overrides):
    value = {
        "schema_version": "2.0", "packet_id": f"packet-{node}", "node_id": node,
        "workspace_root": os.path.realpath(root), "read_set": [f"src/{node}.in"],
        "write_set": [f"src/{node}.py"], "resource_set": [f"resource:{node}"],
        "resource_state": "complete", "dependencies": [], "base_revision": "b" * 64,
        "expected_artifacts": [f"out/{node}.json"], "assertions": ["tests pass"],
        "budget": {"provider_calls": 0, "tokens": 0, "wall_seconds": 30, "cost": 0},
        "route_reference": "route-1", "goal_reference": "goal-1",
    }
    value.update(overrides)
    return value


def _enabled_policy(adaptive, *, activation="production", strategy="adaptive", grant_state="production_qualified"):
    policy = adaptive.load_json(MODULE / "adaptive-v2.policy.json")
    policy["activation_state"] = activation
    policy["strategy"] = strategy
    policy["execution"].update(enabled=True, qualification_state=grant_state, qualified_ceiling=8)
    policy["grants"]["execution_parallelism"].update(
        enabled=True, state=grant_state, qualification_reference="a" * 64, expiry="2030-01-01T00:00:00Z",
    )
    return policy


def test_adaptive_v2_strategy_tiers_shadow_and_rollout_authority():
    adaptive = _load_adaptive_v2()
    now = datetime(2029, 1, 1, tzinfo=timezone.utc)
    for strategy, streak, expected in (
        ("serial", 99, 1), ("fixed_two", 99, 2),
        ("adaptive", 0, 2), ("adaptive", 3, 4), ("adaptive", 6, 8),
    ):
        result = adaptive.decide_admission(
            _enabled_policy(adaptive, strategy=strategy), _facts(verified_streak=streak),
            layer="execution", now=now,
        )
        assert result["desired_count"] == result["admitted_count"] == expected
    shadow = adaptive.decide_admission(
        _enabled_policy(adaptive, activation="shadow"), _facts(verified_streak=3),
        layer="execution", now=now,
    )
    assert shadow["desired_count"] == 2 and shadow["admitted_count"] == 0
    assert "SHADOW_OBSERVATION_ONLY" in shadow["limiting_reasons"]
    denied = adaptive.decide_admission(
        _enabled_policy(adaptive, activation="canary", grant_state="candidate"),
        _facts(), layer="execution", now=now,
    )
    assert denied["limiting_reasons"] == ["CANDIDATE_CANARY_UNAUTHORIZED"]
    selected = adaptive.decide_admission(
        _enabled_policy(adaptive, activation="canary", grant_state="candidate"),
        _facts(candidate_canary_authorized=True, lineage_sha256="0" * 64),
        layer="execution", now=now,
    )
    assert selected["admitted_count"] == 2
    not_selected = adaptive.decide_admission(
        _enabled_policy(adaptive, activation="pilot_wider", grant_state="canary_qualified"),
        _facts(lineage_sha256="8" * 64), layer="execution", now=now,
    )
    assert not_selected["admitted_count"] == 0
    assert "PILOT_NOT_SELECTED" in not_selected["limiting_reasons"]


def test_adaptive_v2_five_grants_and_dependencies_fail_closed():
    adaptive = _load_adaptive_v2()
    policy = adaptive.load_json(MODULE / "adaptive-v2.policy.json")
    missing = copy.deepcopy(policy)
    missing["grants"].pop("temperament")
    with pytest.raises(adaptive.AdaptiveV2Error, match="exactly the five"):
        adaptive.validate_policy(missing)
    schema = adaptive.load_json(MODULE / "adaptive-v2-policy.schema.json")
    assert schema["definitions"]["grant"]["allOf"][0]["then"]["properties"]["expiry"]["type"] == "string"
    no_expiry = _enabled_policy(adaptive)
    no_expiry["grants"]["execution_parallelism"]["expiry"] = None
    with pytest.raises(adaptive.AdaptiveV2Error, match="requires an expiry"):
        adaptive.validate_policy(no_expiry)
    modifier = copy.deepcopy(policy)
    modifier["grants"]["temperament"].update(
        enabled=True, state="canary_qualified", qualification_reference="d" * 64, expiry="2030-01-01T00:00:00Z",
    )
    with pytest.raises(adaptive.AdaptiveV2Error, match="career_kernel"):
        adaptive.validate_policy(modifier)
    career = copy.deepcopy(policy)
    career["grants"]["career_kernel"].update(
        enabled=True, state="canary_qualified", qualification_reference="e" * 64, expiry="2030-01-01T00:00:00Z",
    )
    with pytest.raises(adaptive.AdaptiveV2Error, match="reviewer_concurrency"):
        adaptive.validate_policy(career)


def test_adaptive_v2_review_stage_requires_qualification_and_stable_pilot_lineage():
    adaptive = _load_adaptive_v2()
    review = adaptive.load_json(MODULE / "adaptive-v2.review.json")
    review["activation_state"] = "production"
    members = ("r1", "r2", "r3", "r4")
    assert adaptive.plan_review_stage(
        review, pipeline="S3", selected_members=members, max_model_calls=5,
    )["concurrency"] == 1
    assert adaptive.plan_review_stage(
        review, pipeline="S3", selected_members=members, max_model_calls=5,
        qualification_verified=True,
    )["concurrency"] == 4
    for state, selected_width in (("pilot_limited", 2), ("pilot_wider", 4)):
        review["activation_state"] = state
        assert adaptive.plan_review_stage(
            review, pipeline="S3", selected_members=members, max_model_calls=5,
            qualification_verified=True, lineage_sha256="0" * 64,
        )["concurrency"] == selected_width
        assert adaptive.plan_review_stage(
            review, pipeline="S3", selected_members=members, max_model_calls=5,
            qualification_verified=True, lineage_sha256="f" * 64,
        )["concurrency"] == 1


def test_adaptive_v2_packet_conflicts_cover_case_directory_root_resource_and_alias(tmp_path, monkeypatch):
    adaptive = _load_adaptive_v2()
    nested = tmp_path / "nested"
    nested.mkdir()
    assert not adaptive.packets_conflict(_packet(tmp_path), _packet(tmp_path, "b"))
    assert adaptive.packets_conflict(
        _packet(tmp_path, write_set=["SRC/Output.py"]),
        _packet(tmp_path, "b", read_set=["src/output.PY"]),
    )
    assert adaptive.packets_conflict(
        _packet(tmp_path, write_set=["src/package"]),
        _packet(tmp_path, "b", read_set=["src/package/module.py"]),
    )
    assert adaptive.packets_conflict(_packet(tmp_path), _packet(tmp_path, "b", resource_set=["resource:a"]))
    assert adaptive.packets_conflict(
        _packet(tmp_path, resource_set=[], resource_state="unknown"), _packet(tmp_path, "b"),
    )
    assert adaptive.packets_conflict(_packet(tmp_path), _packet(nested, "b"))
    realpath = adaptive.os.path.realpath
    monkeypatch.setattr(
        adaptive.os.path, "realpath",
        lambda value: realpath(str(value).replace("\\", "/").replace("/linked-src/", "/real-src/")),
    )
    assert adaptive.packets_conflict(
        _packet(tmp_path, write_set=["linked-src/output.py"]),
        _packet(tmp_path, "b", read_set=["real-src/output.py"]),
    )


def _load_portable_switch():
    spec = importlib.util.spec_from_file_location(
        "portable_switch", MODULE / "adaptive_switch.py")
    switch = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(switch)
    return switch


class _TransactionalAdapter:
    def __init__(self):
        self.active = False
        self.transactions = {}
        self.fail_prepare = False
        self.fail_commit = False
        self.fail_rollback = False
        self.fail_finalize = False
        self.committed_states = []

    def prepare(self, transaction_id, desired_state):
        self.transactions[transaction_id] = (self.active, desired_state)
        if self.fail_prepare:
            raise RuntimeError("prepare failed")
        return {"state": "PREPARED"}

    def commit(self, transaction_id):
        if self.fail_commit:
            raise RuntimeError("commit failed")
        _, desired_state = self.transactions[transaction_id]
        self.active = desired_state == "ACTIVE"
        self.committed_states.append(desired_state)
        return {"state": "COMMITTED"}

    def rollback(self, transaction_id):
        if self.fail_rollback:
            raise RuntimeError("rollback failed")
        if transaction_id in self.transactions:
            self.active = self.transactions[transaction_id][0]
        return {"state": "ROLLED_BACK"}

    def finalize(self, transaction_id):
        if self.fail_finalize:
            raise RuntimeError("finalize failed")
        self.transactions.pop(transaction_id, None)
        return {"state": "FINALIZED"}

    def verify(self):
        return {"state": "ACTIVE" if self.active else "INACTIVE"}

    def refresh(self):
        return {"state": "REFRESHED"}


def test_portable_switch_global_subset_and_actual_deactivation(tmp_path):
    switch = _load_portable_switch()
    adapters = {name: _TransactionalAdapter() for name in ("codex", "hermes")}
    owner = switch.PortableSwitch(tmp_path, tuple(adapters), adapters)
    assert owner.status()["global"] == "INACTIVE"
    assert owner.set(("codex",), turn_on=True)["after"]["global"] == "PARTIAL"
    assert owner.set(("hermes",), turn_on=True)["after"]["global"] == "ACTIVE"
    result = owner.set(("codex",), turn_on=False)
    assert result["after"]["global"] == "PARTIAL"
    assert adapters["codex"].active is False
    assert adapters["codex"].committed_states[-1] == "INACTIVE"
    assert owner.set(("hermes",), turn_on=False)["after"]["global"] == "INACTIVE"
    assert adapters["hermes"].active is False


@pytest.mark.parametrize("turn_on", [True, False])
def test_portable_switch_compensates_partial_activation_and_deactivation(
        tmp_path, turn_on):
    switch = _load_portable_switch()
    adapters = {name: _TransactionalAdapter() for name in ("codex", "hermes")}
    owner = switch.PortableSwitch(tmp_path, tuple(adapters), adapters)
    if not turn_on:
        assert owner.set(tuple(adapters), turn_on=True)["result"] == "ACTIVE"
    expected = turn_on is False
    prior_bytes = owner.path.read_bytes() if owner.path.exists() else None
    adapters["hermes"].fail_commit = True
    failed = owner.set(tuple(adapters), turn_on=turn_on)
    assert failed["result"] == "FAILED_ROLLED_BACK"
    assert adapters["codex"].active is expected
    assert adapters["hermes"].active is expected
    assert (owner.path.read_bytes() if owner.path.exists() else None) == prior_bytes
    assert failed["after"]["global"] == ("ACTIVE" if expected else "INACTIVE")


def test_portable_switch_compensates_paper_write_failure(tmp_path, monkeypatch):
    switch = _load_portable_switch()
    adapters = {name: _TransactionalAdapter() for name in ("codex", "hermes")}
    owner = switch.PortableSwitch(tmp_path, tuple(adapters), adapters)
    assert owner.set(("hermes",), turn_on=True)["result"] == "PARTIAL"
    prior_bytes = owner.path.read_bytes()

    def fail_write(_value):
        raise OSError("disk full")

    monkeypatch.setattr(owner, "_write", fail_write)
    failed = owner.set(("codex",), turn_on=True)
    assert failed["result"] == "FAILED_ROLLED_BACK"
    assert adapters["codex"].active is False
    assert adapters["hermes"].active is True
    assert owner.path.read_bytes() == prior_bytes


def test_portable_switch_detects_unrestored_paper_state(tmp_path, monkeypatch):
    switch = _load_portable_switch()
    adapters = {name: _TransactionalAdapter() for name in ("codex", "hermes")}
    owner = switch.PortableSwitch(tmp_path, tuple(adapters), adapters)
    assert owner.set(("hermes",), turn_on=True)["result"] == "PARTIAL"
    adapters["codex"].fail_commit = True

    def corrupt_restore(_prior_bytes):
        owner.path.write_bytes(b"corrupt")

    monkeypatch.setattr(owner, "_restore", corrupt_restore)
    failed = owner.set(("codex",), turn_on=True)
    assert failed["result"] == "ROLLBACK_INCOMPLETE"
    assert {"harness": "paper_state", "phase": "verify_restoration"} in failed["rollback_errors"]


def test_portable_switch_reports_incomplete_rollback_and_invalid_state(tmp_path):
    switch = _load_portable_switch()
    adapters = {name: _TransactionalAdapter() for name in ("codex", "hermes")}
    owner = switch.PortableSwitch(tmp_path, tuple(adapters), adapters)
    adapters["codex"].fail_rollback = True
    adapters["hermes"].fail_commit = True
    failed = owner.set(tuple(adapters), turn_on=True)
    assert failed["result"] == "ROLLBACK_INCOMPLETE"
    assert failed["after"]["global"] == "INVALID"
    assert adapters["codex"].active is True
    assert not owner.path.exists()


def test_portable_switch_status_verifies_disabled_adapters(tmp_path):
    switch = _load_portable_switch()
    adapters = {name: _TransactionalAdapter() for name in ("codex", "hermes")}
    owner = switch.PortableSwitch(tmp_path, tuple(adapters), adapters)
    adapters["codex"].active = True
    assert owner.status()["global"] == "INVALID"


def test_portable_switch_cli_operates_configured_fake_adapters(tmp_path):
    adapter_module = tmp_path / "recipient_adapters.py"
    adapter_module.write_text(
        """from pathlib import Path
HARNESS_REGISTRY = ("codex", "hermes")

class Adapter:
    def __init__(self, root, name):
        self.path = Path(root) / ("external-" + name)
        self.transactions = {}
    def prepare(self, transaction_id, desired_state):
        self.transactions[transaction_id] = (self.path.exists(), desired_state)
        return {"state": "PREPARED"}
    def commit(self, transaction_id):
        _prior, desired = self.transactions[transaction_id]
        if desired == "ACTIVE":
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text("active", encoding="utf-8")
        elif self.path.exists():
            self.path.unlink()
        return {"state": "COMMITTED"}
    def rollback(self, transaction_id):
        prior, _desired = self.transactions.get(transaction_id, (False, "INACTIVE"))
        if prior:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text("active", encoding="utf-8")
        elif self.path.exists():
            self.path.unlink()
        return {"state": "ROLLED_BACK"}
    def finalize(self, transaction_id):
        self.transactions.pop(transaction_id, None)
        return {"state": "FINALIZED"}
    def verify(self):
        return {"state": "ACTIVE" if self.path.exists() else "INACTIVE"}
    def refresh(self):
        return {"state": "REFRESHED"}

def build_adapters(state_root):
    return {name: Adapter(state_root, name) for name in HARNESS_REGISTRY}
""",
        encoding="utf-8",
    )
    base = [
        sys.executable, str(MODULE / "adaptive-switch.py"),
        "--state-root", str(tmp_path / "state"),
        "--adapter-module", str(adapter_module),
    ]
    activated = subprocess.run(
        [*base, "on", "--global"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert activated.returncode == 0, activated.stdout + activated.stderr
    assert json.loads(activated.stdout)["activation_changes"] == 2
    deactivated = subprocess.run(
        [*base, "off", "--harness", "codex"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert deactivated.returncode == 0, deactivated.stdout + deactivated.stderr
    receipt = json.loads(deactivated.stdout)
    assert receipt["status"] == "PARTIAL" and receipt["activation_changes"] == 1
    assert not (tmp_path / "state" / "external-codex").exists()
    assert (tmp_path / "state" / "external-hermes").is_file()
    status = subprocess.run(
        [*base, "status"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert status.returncode == 0
    assert json.loads(status.stdout)["status"] == "PARTIAL"

def test_portable_switch_cli_missing_adapter_is_nonzero():
    process = subprocess.run(
        [sys.executable, str(MODULE / "adaptive-switch.py"), "on", "--global"],
        cwd=MODULE, text=True, capture_output=True, check=False)
    assert process.returncode == 3
    assert json.loads(process.stdout) == {
        "activation_changes": 0, "command": "on",
        "status": "ADAPTER_REQUIRED", "targets": ["codex", "hermes"]}
    invalid = subprocess.run(
        [sys.executable, str(MODULE / "adaptive-switch.py"), "on"],
        cwd=MODULE, text=True, capture_output=True, check=False)
    assert invalid.returncode == 2


def test_portable_orca_observer_switch_cli_is_simple_and_inactive_by_default(tmp_path):
    base = [
        sys.executable, str(MODULE / "orca-observer.py"),
        "--state-root", str(tmp_path / "state"),
    ]
    initial = subprocess.run(
        [*base, "status"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert initial.returncode == 0
    assert json.loads(initial.stdout)["status"] == "INACTIVE"
    active = subprocess.run(
        [*base, "on", "--global"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert active.returncode == 0
    active_value = json.loads(active.stdout)
    assert active_value["activation_changes"] == len(
        active_value["result"]["after"]["enabled_harnesses"]
    )
    partial = subprocess.run(
        [*base, "off", "--harness", "codex"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    value = json.loads(partial.stdout)
    assert partial.returncode == 0
    assert value["status"] == "PARTIAL"
    assert value["result"]["after"]["authority"] == {
        "canonical_control": "orchestration-switches.json",
    }


def test_portable_unified_switch_is_simple_and_inactive_by_default(tmp_path):
    base = [
        sys.executable, str(MODULE / "orchestration-control.py"),
        "--state-root", str(tmp_path / "state"),
    ]
    initial = subprocess.run(
        [*base, "status"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert initial.returncode == 0
    assert json.loads(initial.stdout)["global"] == "INACTIVE"
    active = subprocess.run(
        [*base, "all", "full", "--global"], cwd=MODULE, text=True,
        capture_output=True, check=False)
    assert active.returncode == 0, active.stdout + active.stderr
    assert json.loads(active.stdout)["result"] == "ACTIVE"
    partial = subprocess.run(
        [*base, "memory", "off", "--harness", "codex"], cwd=MODULE,
        text=True, capture_output=True, check=False)
    assert partial.returncode == 0
    status = subprocess.run(
        [*base, "status", "--feature", "memory"], cwd=MODULE,
        text=True, capture_output=True, check=False)
    assert json.loads(status.stdout)["features"]["memory"]["global"] == "PARTIAL"


def test_adaptive_stage_includes_orca_switch_files():
    manager_path = MODULE / "manage-adaptive-v2.py"
    spec = importlib.util.spec_from_file_location("adaptive_manager_orca", manager_path)
    manager = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(manager)
    assert {
        "orca-observer.py", "orca_observer_switch.py",
        "orchestration-control.py", "orchestration_switch.py",
    } <= set(manager.MANAGED_FILES)


def test_projection_rejects_changed_adapter_authority(tmp_path):
    import shutil

    spec = importlib.util.spec_from_file_location("adaptive_verifier", MODULE / "verify-adaptive-v2.py")
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    root = Path(os.environ.get("STARLOTUS_SOURCE_WORKSPACE", ROOT.parent))
    require_input(root / "hermes-agent-self-evolution", workspace=True)
    package = tmp_path / "projection"
    shutil.copytree(MODULE, package)
    config = package / "config/orca-harness-adapters.json"
    data = json.loads(config.read_text(encoding="utf-8"))
    data["adapters"]["codex"]["qualification"] = "production"
    config.write_text(json.dumps(data), encoding="utf-8")
    errors = verifier.verify_projection_interfaces(root / "hermes-agent-self-evolution", package)
    assert errors == ["portable adapter scope or qualification differs"]


def _orca_safety_functions(path):
    """Run shipped functions with test-owned broker dependencies, never a live runtime."""
    import ast
    import types
    tree = ast.parse(path.read_text(encoding='utf-8'))
    nodes = [ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0)]
    nodes += [n for n in tree.body if isinstance(n, ast.Import)
              or isinstance(n, ast.ImportFrom) and n.level == 0 and n.module != '__future__'
              and not n.module.startswith('prime_bridge')]
    nodes += [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    nodes += [n for n in tree.body if isinstance(n, ast.Assign)
              and any(isinstance(target, ast.Name) and target.id == 'PRE_DISPATCH_STAGES'
                      for target in n.targets)]
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'OrcaExecutionProvider']:
        nodes += [n for n in cls.body if isinstance(n, ast.FunctionDef)]
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'OrcaExecutionService']:
        method = copy.deepcopy(next(n for n in cls.body if isinstance(n, ast.AsyncFunctionDef) and n.name == 'call'))
        method.name = 'service_call'
        nodes.append(method)
    namespace = {'OrcaExecutionError': type('OrcaExecutionError', (RuntimeError,), {}),
                 'TERMINAL': {'passed', 'failed', 'cancelled'},
                 'TERMINAL_STATES': {'completed', 'failed', 'cancelled', 'abandoned'},
                 'PRE_DISPATCH_STAGES': set(), 'IDENTIFIER': __import__('re').compile(r'[A-Za-z0-9._:/+-]+\Z'),
                 'QUALIFICATION_SCHEMA_VERSION': '1.1',
                 'UNIVERSAL_HARNESS_REGISTRY': ('codex', 'hermes')}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), str(path), 'exec'), namespace)
    return namespace


def _orca_safety_provider(tmp_path, harness='hermes', *, legacy=False):
    from types import SimpleNamespace as NS
    functions = _orca_safety_functions(MODULE/'prime_bridge/orca_execution.py')
    calls = []
    def call(arguments, **options):
        calls.append(list(arguments))
        if harness == 'hermes':
            raise AssertionError('Unverified Hermes transport reached an Orca effect')
        entity = 'terminal' if arguments[0] == 'terminal' else {
            'run-create': 'run', 'task-create': 'task', 'worker-start': 'dispatch'}[arguments[1]]
        return {'result': {entity: {'id': entity+'1'}}}
    adapter = NS(harness=harness, native=harness != 'hermes', launch='terminal' if harness == 'hermes' else 'native',
                 command=('hermes', '--profile', 'workspace'), agent=harness, qualification='configured')
    receipt = {'harness': harness, 'job_id': 'job1', 'worktree': str(tmp_path), 'declared_paths': ['a.py']}
    record = {'harness': harness, 'job_id': 'job1', 'lifecycle': 'completed', 'terminal_direct': True,
              'dispatch_id': 'dispatch1', 'terminal_handle': 'terminal1', 'binding_id': 'binding1'}
    def load(_):
        if legacy: return record
        raise functions['OrcaExecutionError']('no previous execution')
    provider = NS(registry=NS(get=lambda _: adapter, source_sha256='a'*64),
                  transport=NS(_binding=lambda _: (receipt, {}), bind_orca=lambda *args: None),
                  ledger=NS(get=lambda _: {'status': 'running'}),
                  client=NS(call=call, available=lambda: True, coordinator_command=lambda: 'fixture-shell'),
                  _permit=lambda *args: None, _authority=lambda *args: None,
                  probe=lambda _: {'status': 'READY'}, _load=load,
                  _store=lambda value: value, _note=lambda *args: None)
    return functions, provider, calls


@pytest.mark.parametrize('operation', ['start', 'retry', 'show'])
def test_orca_high_unverified_hermes_completion_refuses_before_effects(tmp_path, operation):
    functions, provider, calls = _orca_safety_provider(tmp_path, legacy=operation != 'start')
    args = {'binding_id': 'binding1'} if operation == 'start' else {}
    if operation == 'start':
        args.update(objective='Fix one file', task_spec='Edit a.py', context={'request_id': 'request1'}, model='selected-model')
    elif operation == 'retry':
        args.update(context={'request_id': 'request1'}, model='selected-model')
    with pytest.raises(functions['OrcaExecutionError'], match='completion'):
        if operation == 'start': functions[operation](provider, **args)
        else: functions[operation](provider, 'binding1', **args)
    assert calls == []


def test_orca_high_probe_exposes_unverified_completion_without_runtime_calls(tmp_path):
    functions, provider, calls = _orca_safety_provider(tmp_path)
    result = functions['probe'](provider, 'hermes')
    assert result['status'] == 'BLOCKED'
    assert result['reason'] == 'HERMES_COMPLETION_UNVERIFIED'
    assert calls == []


@pytest.mark.parametrize('operation,expected', [('stop','cancelled'),('abandon','abandoned'),('release','abandoned')])
def test_orca_high_legacy_cleanup_never_claims_verified_completion(tmp_path, operation, expected):
    functions, provider, calls = _orca_safety_provider(tmp_path, legacy=True)
    record = provider._load('binding1')
    record['coordinator_terminal_handle'] = 'coordinator1'
    def close_only(arguments, **options):
        assert arguments[:2] == ['terminal','close']
        calls.append(list(arguments))
        return {'result': {}}
    provider.client.call = close_only
    result = functions['_worker_mutation'](provider, 'binding1', operation)
    assert result['canonical_status_changed'] is False
    assert result['execution']['lifecycle'] == expected
    assert result['execution']['terminal_closed'] is True
    assert len(calls) == (2 if operation == 'release' else 1)


def test_orca_high_native_codex_launch_retains_explicit_model(tmp_path):
    functions, provider, calls = _orca_safety_provider(tmp_path, harness='codex')
    result = functions['start'](provider, binding_id='binding1', objective='Fix one file',
        task_spec='Edit a.py', context={'request_id': 'request1'}, model='selected-model', effort='medium')
    assert result['lifecycle'] == 'ready'
    worker = next(row for row in calls if row[:2] == ['orchestration', 'worker-start'])
    assert worker[worker.index('--model')+1] == 'selected-model'
    assert worker[worker.index('--effort')+1] == 'medium'


def _orca_qualification_functions(tmp_path):
    from types import SimpleNamespace as NS
    functions = _orca_safety_functions(MODULE/'scripts/qualify-orca-coding.py')
    registry = NS(get=lambda _: NS(native=False, launch='terminal', command=('hermes','--profile','workspace')))
    functions.update(ROOT=tmp_path, host_key=lambda: b'test-authority-key-only-0000000000',
        OrcaHarnessRegistry=NS(load=lambda _: registry),
        _profile_route=lambda *args: ({'model': 'default-model', 'fingerprint': 'a'*64}, {}),
        qualification_contract_sha256=lambda: 'b'*64,
        OrcaCLI=lambda **kwargs: NS(executable='fixture'),
        orca_material_fingerprint=lambda *args: {'adapter_sha256':'c'*64, 'orca_executable_sha256':'d'*64})
    return functions, registry


@pytest.mark.parametrize('profile', ['workspace','selected-profile'])
def test_orca_high_native_hermes_argv_binds_selected_model_and_profile(tmp_path, profile):
    functions, registry = _orca_qualification_functions(tmp_path)
    command = functions['_hermes_native_command'](registry, tmp_path, 'bounded prompt',
                                                 model='selected-model', profile=profile)
    assert command.count('--model') == command.count('--profile') == 1
    assert command[command.index('--model')+1] == 'selected-model'
    assert command[command.index('--profile')+1] == profile
    assert command[-1] == 'bounded prompt'


def test_orca_high_hermes_qualification_refuses_before_native_models(tmp_path):
    functions, _ = _orca_qualification_functions(tmp_path)
    def forbidden(*args, **kwargs): raise AssertionError('Unverified transport reached qualification work')
    functions.update(_build_repo=forbidden, _run=forbidden, _run_until_artifact=forbidden)
    with pytest.raises(SystemExit, match='completion'):
        functions['main'](['--harness','hermes','--model','selected-model','--state-root',str(tmp_path/'state')])
    assert not (tmp_path/'state').exists()


def _signed_orca_fixture(functions, schema, records):
    value = {'schema_version': schema, 'provider':'orca', 'records':records}
    value['authority_hmac_sha256'] = functions['hmac'].new(
        b'test-authority-key-only-0000000000', json.dumps(value,sort_keys=True,separators=(',',':')).encode(),
        functions['hashlib'].sha256).hexdigest()
    return value


def test_orca_high_legacy_migration_cannot_certify_current_runtime(tmp_path):
    functions, registry = _orca_qualification_functions(tmp_path)
    record = {'status':'qualified','harness':'hermes','expires_at':'2099-01-01T00:00:00Z',
              'evidence_sha256':'e'*64,'route_sha256':'f'*64}
    path = tmp_path/'qualification.json'
    original = (json.dumps(_signed_orca_fixture(functions,'1.0',{'hermes':record}))+'\n').encode()
    path.write_bytes(original)
    with pytest.raises(RuntimeError, match='fresh qualification'):
        functions['_migrate_persistent_store'](path,b'test-authority-key-only-0000000000',registry)
    assert path.read_bytes() == original
    assert not path.with_suffix('.json.tmp').exists()


def test_orca_high_current_material_store_remains_readable(tmp_path):
    functions, _ = _orca_qualification_functions(tmp_path)
    path = tmp_path/'qualification.json'
    path.write_text(json.dumps(_signed_orca_fixture(functions,'1.1',{})))
    assert functions['_qualification_records'](path,b'test-authority-key-only-0000000000') == {}
    with pytest.raises(RuntimeError, match='authority validation'):
        functions['_qualification_records'](path,b'wrong-authority-key')


@pytest.mark.parametrize('exit_code', [0,7])
def test_orca_high_native_completion_uses_actual_process_exit(tmp_path, exit_code):
    functions, _ = _orca_qualification_functions(tmp_path)
    functions['_target_check'] = lambda _: [sys.executable,'-c','pass']
    command = [sys.executable,'-c',f'import time; time.sleep(0.15); raise SystemExit({exit_code})']
    result, elapsed, mode = functions['_run_until_artifact'](command,cwd=tmp_path,name='alpha',timeout=10)
    assert result.returncode == exit_code
    assert mode == 'process_exit'
    assert elapsed >= 0.1


def test_orca_high_old_native_baseline_protocol_is_not_reused(tmp_path):
    functions, _ = _orca_qualification_functions(tmp_path)
    legacy = {name: functions['_prompt'](name) for name in ('alpha','beta')}
    old_hash = functions['hashlib'].sha256(json.dumps(legacy,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert functions['_protocol_sha256']() != old_hash


def test_orca_high_conformance_rejects_removed_completion_guards(monkeypatch):
    verifier_path = MODULE/'verify-adaptive-v2.py'
    spec = importlib.util.spec_from_file_location('high_orca_conformance', verifier_path)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    execution = MODULE/'prime_bridge/orca_execution.py'
    original = Path.read_text
    def without_guards(path, *args, **kwargs):
        text = original(path, *args, **kwargs)
        if path == execution:
            return text.replace('_require_completion_protocol(adapter)', 'pass')
        return text
    monkeypatch.setattr(Path, 'read_text', without_guards)
    assert 'portable Orca completion admission boundary is incomplete' in verifier.verify()


def test_orca_high_raw_service_refuses_before_preparing_worktree(tmp_path):
    import asyncio
    from types import SimpleNamespace as NS
    functions, provider, calls = _orca_safety_provider(tmp_path)
    prepared = []
    def forbidden_prepare(**kwargs):
        prepared.append(kwargs)
        raise AssertionError('Unverified service reached worktree allocation')
    provider.transport.prepare = forbidden_prepare
    provider.allocate_worktree = lambda *args: pytest.fail('Unverified allocator was invoked')
    service = NS(provider=provider, worktree_root=tmp_path/'worktrees')
    arguments={'objective':'Fix one file','task_spec':'Edit a.py','task_id':'task1',
               'contract_sha256':'a'*64,'declared_paths':['a.py'],'model':'selected-model'}
    context={'job_id':'job1','harness':'hermes','profile':'workspace','request_id':'request1','capability_receipt':'fixture'}
    with pytest.raises(functions['OrcaExecutionError'],match='completion'):
        asyncio.run(functions['service_call'](service,'start',arguments,context))
    assert prepared == calls == []


@pytest.mark.parametrize('ceiling', [0,1,3,8,-1])
def test_orca_high_qualification_refuses_untested_parallel_ceiling(tmp_path, capsys, ceiling):
    functions, _ = _orca_qualification_functions(tmp_path)
    def forbidden(*args,**kwargs):raise AssertionError('Untested ceiling reached canary work')
    functions['_build_repo'] = forbidden
    with pytest.raises(SystemExit) as error:
        functions['main'](['--harness','codex','--max-parallel',str(ceiling)])
    assert error.value.code == 2
    assert 'invalid choice' in capsys.readouterr().err


def test_orca_high_two_worker_ceiling_reaches_authorized_canary_boundary(tmp_path):
    functions, _ = _orca_qualification_functions(tmp_path)
    class Boundary(RuntimeError):pass
    def canary(*args,**kwargs):raise Boundary('Canary setup reached')
    functions['_build_repo'] = canary
    with pytest.raises(Boundary):
        functions['main'](['--harness','codex','--max-parallel','2'])


@pytest.mark.parametrize('failure', ['timeout', 'transport-error', 'malformed-response'])
def test_orca_high_lost_dispatch_response_stays_active_and_blocks_drain(tmp_path, failure):
    import sqlite3
    functions, provider, calls = _orca_safety_provider(tmp_path, harness='codex')
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE orca_executions (harness TEXT, record_json TEXT)')
    saved = []
    def store(record):
        saved.append(copy.deepcopy(record))
        db.execute('DELETE FROM orca_executions')
        db.execute('INSERT INTO orca_executions VALUES (?,?)', ('codex', json.dumps(record)))
        db.commit()
        return record
    functions['validate_safe'] = lambda value: None
    provider._store = store
    def load(_):
        if not saved:
            raise functions['OrcaExecutionError']('no previous execution')
        return copy.deepcopy(saved[-1])
    provider._load = load
    provider.ledger._connect = lambda: db
    provider.active_workers = lambda selected: functions['active_workers'](provider, selected)
    provider._settle_pre_dispatch_failure = lambda record: functions['_settle_pre_dispatch_failure'](provider, record)
    original = provider.client.call
    def accepted_then_lost(arguments, **options):
        if arguments[:2] != ['orchestration', 'worker-start']:
            return original(arguments, **options)
        calls.append(list(arguments))
        if failure == 'timeout': raise TimeoutError('Response lost after dispatch')
        if failure == 'transport-error': raise functions['OrcaExecutionError']('Response lost after dispatch')
        return {'result': {}}
    provider.client.call = accepted_then_lost
    try:
        with pytest.raises((TimeoutError, functions['OrcaExecutionError'])):
            functions['start'](provider, binding_id='binding1', objective='Fix one file',
                task_spec='Edit a.py', context={'request_id':'request1'}, model='selected-model')
        assert saved[-1]['lifecycle'] == 'outcome_unknown'
        assert saved[-1]['stage'] == 'worker-dispatch-requested'
        assert saved[-2]['stage'] == 'worker-dispatch-requested'
        assert saved[-2]['worker_request_id'] == saved[-1]['worker_request_id']
        assert len(provider.active_workers(['codex'])) == 1
        drained = functions['drain'](provider, ['codex'])
        assert drained['status'] == 'INCOMPLETE'
        assert drained['failures'][0]['reason'] == 'DISPATCH_UNKNOWN'
        assert not any(row[:2] == ['terminal','close'] for row in calls)
    finally:
        db.close()


def test_orca_high_true_pre_dispatch_failure_still_closes_coordinator(tmp_path):
    functions, provider, calls = _orca_safety_provider(tmp_path, harness='codex')
    saved = []
    provider._store = lambda record: saved.append(copy.deepcopy(record))
    provider._settle_pre_dispatch_failure = lambda record: functions['_settle_pre_dispatch_failure'](provider, record)
    original = provider.client.call
    def fail_before_worker(arguments, **options):
        if arguments[:2] == ['orchestration','task-create']:
            raise TimeoutError('No worker request made')
        return original(arguments, **options)
    provider.client.call = fail_before_worker
    with pytest.raises(TimeoutError):
        functions['start'](provider, binding_id='binding1', objective='Fix one file',
            task_spec='Edit a.py', context={'request_id':'request1'})
    assert saved[-1]['lifecycle'] == 'failed'
    assert saved[-1]['stage'] == 'pre-dispatch-failed'
    assert any(row[:2] == ['terminal','close'] for row in calls)
    assert not any(row[:2] == ['orchestration','worker-start'] for row in calls)


@pytest.mark.parametrize('exists', [True, False])
def test_orca_high_imported_native_timing_refuses_before_canary_effects(tmp_path, exists):
    functions, _ = _orca_qualification_functions(tmp_path)
    baseline = tmp_path/'invented-baseline.json'
    original = json.dumps({'kind':'real-coding-ab', 'harness':'codex', 'model':'gpt-5.6-luna',
        'profile':'workspace', 'route_sha256':'a'*64, 'protocol_sha256':functions['_protocol_sha256'](),
        'native':{'seconds':1e100, 'runs':[{'returncode':0,'target_test_returncode':0}]*2}}).encode()
    if exists: baseline.write_bytes(original)
    def forbidden(*args, **kwargs): raise AssertionError('Imported timing reached canary work')
    functions.update(_build_repo=forbidden, _run=forbidden, _run_until_artifact=forbidden)
    with pytest.raises(SystemExit, match='fresh native measurement'):
        functions['main'](['--harness','codex','--native-baseline',str(baseline),
                          '--state-root',str(tmp_path/'state')])
    assert not (tmp_path/'state').exists()
    assert baseline.read_bytes() == original if exists else not baseline.exists()


@pytest.mark.parametrize('failure', ['timeout', 'malformed-response', 'rebind-error'])
def test_orca_high_retry_lost_outcome_cannot_hide_behind_terminal_prior_attempt(tmp_path, failure):
    import sqlite3
    functions, provider, calls = _orca_safety_provider(tmp_path, harness='codex', legacy=True)
    record = provider._load('binding1')
    record.update(terminal_direct=False, lifecycle='failed', run_id='run1', task_id='task1', dispatch_id='prior1')
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE orca_executions (harness TEXT, record_json TEXT)')
    saved = []
    def store(value):
        saved.append(copy.deepcopy(value))
        db.execute('DELETE FROM orca_executions')
        db.execute('INSERT INTO orca_executions VALUES (?,?)',('codex',json.dumps(value)))
        db.commit()
        return value
    store(record)
    functions['validate_safe'] = lambda value: None
    provider._store = store
    provider.ledger._connect = lambda: db
    provider.active_workers = lambda selected: functions['active_workers'](provider, selected)
    def dispatch(arguments, **options):
        calls.append(list(arguments))
        if failure == 'timeout': raise TimeoutError('Accepted retry response lost')
        if failure == 'malformed-response': return {'result':{}}
        return {'result':{'dispatch':{'id':'new1'}}}
    provider.client.call = dispatch
    def rebind(*args): raise RuntimeError('Rebind response lost')
    provider.transport.rebind_orca = rebind
    try:
        with pytest.raises((TimeoutError, functions['OrcaExecutionError'], RuntimeError)):
            functions['retry'](provider,'binding1',context={'request_id':'request1'},model='selected-model')
        assert saved[-1]['lifecycle'] == 'outcome_unknown'
        assert saved[-1]['stage'] == 'worker-retry-requested'
        assert saved[-1]['dispatch_id'] is None
        assert saved[-1]['retry_of_dispatch_id'] == 'prior1'
        assert saved[-1]['worker_request_id']
        assert len(provider.active_workers(['codex'])) == 1
        provider.stop = lambda binding: functions['_worker_mutation'](provider,binding,'stop')
        result = functions['drain'](provider,['codex'])
        assert result['status'] == 'INCOMPLETE'
        assert result['failures'][0]['reason'] == 'DISPATCH_UNKNOWN'
        assert len(calls) == 1
    finally:
        db.close()


def test_orca_high_successful_retry_keeps_explicit_selection_and_compare_swap(tmp_path):
    functions, provider, calls = _orca_safety_provider(tmp_path,harness='codex',legacy=True)
    record = provider._load('binding1')
    record.update(terminal_direct=False,lifecycle='completed',run_id='run1',task_id='task1',dispatch_id='prior1')
    saved = []
    provider._store = lambda value: saved.append(copy.deepcopy(value))
    rebinding = []
    provider.transport.rebind_orca = lambda *args: rebinding.append(args)
    result = functions['retry'](provider,'binding1',context={'request_id':'request1'},
                                model='selected-model',effort='medium')
    assert result['lifecycle'] == 'ready' and result['dispatch_id'] == 'dispatch1'
    assert result['prior_dispatches'] == ['prior1']
    assert rebinding == [('binding1','prior1','dispatch1')]
    assert saved[0]['lifecycle'] == 'outcome_unknown' and saved[0]['dispatch_id'] is None
    request = next(row for row in calls if row[:2] == ['orchestration','worker-start'])
    assert request[request.index('--retry-of')+1] == 'prior1'
    assert request[request.index('--model')+1] == 'selected-model'
    assert request[request.index('--effort')+1] == 'medium'


def _orca_terminal_retry_fixture(tmp_path):
    import sqlite3
    functions, provider, calls = _orca_safety_provider(tmp_path,harness='codex',legacy=True)
    adapter = provider.registry.get('codex')
    adapter.native = False
    adapter.launch = 'terminal'
    functions['_terminal_adapter_command'] = lambda *args, **kwargs: 'fixture-codex'
    record = provider._load('binding1')
    record.update(terminal_direct=False,lifecycle='completed',run_id='run1',task_id='task1',
                  dispatch_id='prior1',terminal_handle='old-terminal',
                  coordinator_terminal_handle='old-coordinator',stage='worker-completed')
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE orca_executions (harness TEXT, record_json TEXT)')
    saved = []
    def store(value):
        saved.append(copy.deepcopy(value))
        db.execute('DELETE FROM orca_executions')
        db.execute('INSERT INTO orca_executions VALUES (?,?)',('codex',json.dumps(value)))
        db.commit()
        return value
    store(record)
    functions['validate_safe'] = lambda value: None
    provider._store = store
    provider.ledger._connect = lambda: db
    provider.active_workers = lambda selected: functions['active_workers'](provider,selected)
    provider.transport.rebind_orca = lambda *args: None
    return functions, provider, calls, saved, db


@pytest.mark.parametrize('status',['passed','failed','cancelled'])
@pytest.mark.parametrize('native',[True,False])
def test_orca_high_retry_terminal_prime_job_refuses_before_effects(tmp_path,status,native):
    functions, provider, calls, saved, db = _orca_terminal_retry_fixture(tmp_path)
    provider.registry.get('codex').native = native
    provider.ledger.get = lambda _: {'status':status}
    functions['_wait_terminal_agent_ready'] = lambda *args, **kwargs: None
    before = copy.deepcopy(saved[-1])
    try:
        with pytest.raises(functions['OrcaExecutionError'],match='terminal Prime job'):
            functions['retry'](provider,'binding1',context={'request_id':'request1'},model='selected-model')
        assert calls == []
        assert saved == [before]
    finally:
        db.close()


@pytest.mark.parametrize('original_lifecycle',['completed','outcome_unknown'])
@pytest.mark.parametrize('cleanup_fails',[False,True])
def test_orca_high_retry_readiness_failure_cleans_only_new_terminal(tmp_path,original_lifecycle,cleanup_fails):
    functions, provider, calls, saved, db = _orca_terminal_retry_fixture(tmp_path)
    record = provider._load('binding1')
    record['lifecycle'] = original_lifecycle
    provider._store(record)
    def call(arguments, **options):
        calls.append(list(arguments))
        if arguments[:2] == ['terminal','create']:
            return {'result':{'terminal':{'id':'new-terminal'}}}
        assert arguments == ['terminal','close','--terminal','new-terminal']
        if cleanup_fails: raise functions['OrcaExecutionError']('Close response lost')
        return {'result':{}}
    def not_ready(*args, **kwargs): raise TimeoutError('Retry terminal never became ready')
    provider.client.call = call
    functions['_wait_terminal_agent_ready'] = not_ready
    try:
        with pytest.raises((TimeoutError,functions['OrcaExecutionError'])):
            functions['retry'](provider,'binding1',context={'request_id':'request1'},model='selected-model')
        if cleanup_fails:
            assert saved[-1]['lifecycle'] == 'outcome_unknown'
            assert saved[-1]['stage'] == 'retry-terminal-cleanup-unknown'
            assert saved[-1]['terminal_handle'] == 'new-terminal'
            assert saved[-1]['dispatch_id'] is None
            assert functions['drain'](provider,['codex'])['status'] == 'INCOMPLETE'
        else:
            assert saved[-1]['lifecycle'] == original_lifecycle
            assert saved[-1]['dispatch_id'] == 'prior1'
            assert saved[-1]['terminal_handle'] == 'old-terminal'
        assert [row for row in calls if row[:2] == ['terminal','close']] == [
            ['terminal','close','--terminal','new-terminal']]
        assert not any(row[:2] == ['orchestration','worker-start'] for row in calls)
    finally:
        db.close()


@pytest.mark.parametrize('failure',['timeout','malformed-response'])
def test_orca_high_retry_terminal_creation_uncertainty_blocks_drain(tmp_path,failure):
    functions, provider, calls, saved, db = _orca_terminal_retry_fixture(tmp_path)
    def call(arguments, **options):
        calls.append(list(arguments))
        assert arguments[:2] == ['terminal','create']
        if failure == 'timeout': raise TimeoutError('Terminal create response lost')
        return {'result':{}}
    provider.client.call = call
    try:
        with pytest.raises((TimeoutError,functions['OrcaExecutionError'])):
            functions['retry'](provider,'binding1',context={'request_id':'request1'},model='selected-model')
        assert saved[-1]['lifecycle'] == 'outcome_unknown'
        assert saved[-1]['stage'] == 'retry-terminal-create-requested'
        assert saved[-1]['dispatch_id'] is None
        assert saved[-1]['terminal_handle'] is None
        assert functions['drain'](provider,['codex'])['status'] == 'INCOMPLETE'
        assert len(calls) == 1
    finally:
        db.close()


def test_orca_high_terminal_retry_success_preserves_prior_resources_and_rebinds(tmp_path):
    functions, provider, calls, saved, db = _orca_terminal_retry_fixture(tmp_path)
    functions['_wait_terminal_agent_ready'] = lambda *args, **kwargs: None
    def call(arguments, **options):
        calls.append(list(arguments))
        if arguments[:2] == ['terminal','create']:
            return {'result':{'terminal':{'id':'new-terminal'}}}
        assert arguments[:2] == ['orchestration','worker-start']
        return {'result':{'dispatch':{'id':'new-dispatch'}}}
    provider.client.call = call
    rebinding = []
    provider.transport.rebind_orca = lambda *args: rebinding.append(args)
    try:
        result = functions['retry'](provider,'binding1',context={'request_id':'request1'},model='selected-model')
        assert result['lifecycle'] == 'ready' and result['dispatch_id'] == 'new-dispatch'
        assert result['terminal_handle'] == 'new-terminal'
        assert result['coordinator_terminal_handle'] == 'old-coordinator'
        assert rebinding == [('binding1','prior1','new-dispatch')]
        assert saved[1]['stage'] == 'retry-terminal-create-requested'
        assert saved[1]['dispatch_id'] is None
        assert all(row[:2] != ['terminal','close'] for row in calls)
    finally:
        db.close()


@pytest.mark.parametrize('native',[True,False])
def test_orca_high_retry_job_ending_during_preparation_cannot_dispatch(tmp_path,native):
    functions, provider, calls, saved, db = _orca_terminal_retry_fixture(tmp_path)
    provider.registry.get('codex').native = native
    job = {'status':'running'}
    provider.ledger.get = lambda _: job
    def permit(harness,operation):
        if native and operation == 'remote': job['status'] = 'cancelled'
    provider._permit = permit
    def ready(*args, **kwargs): job['status'] = 'failed'
    functions['_wait_terminal_agent_ready'] = ready
    def call(arguments, **options):
        calls.append(list(arguments))
        if arguments[:2] == ['terminal','create']:
            return {'result':{'terminal':{'id':'new-terminal'}}}
        if arguments[:2] == ['terminal','close']:
            assert arguments[-1] == 'new-terminal'
            return {'result':{}}
        return {'result':{'dispatch':{'id':'new-dispatch'}}}
    provider.client.call = call
    try:
        with pytest.raises(functions['OrcaExecutionError'],match='terminal Prime job'):
            functions['retry'](provider,'binding1',context={'request_id':'request1'},
                                model='selected-model',environment='remote1')
        assert not any(row[:2] == ['orchestration','worker-start'] for row in calls)
        assert saved[-1]['dispatch_id'] == 'prior1'
        assert saved[-1]['lifecycle'] == 'completed'
        if not native:
            assert calls[-1] == ['terminal','close','--terminal','new-terminal']
    finally:
        db.close()
