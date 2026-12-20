#!/usr/bin/env python3
"""Human-facing activation, deactivation, status, and diagnostics for Orca."""
from __future__ import annotations

import argparse
import hashlib
import re
from datetime import datetime, timezone
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from prime_bridge.harness_registry import (  # noqa: E402
    UNIVERSAL_HARNESS_REGISTRY,
)
PRIORITY_HARNESSES = (
    "codex", "hermes", "moa", "cursor", "dsh", "pi", "opencode",
)
DEFERRED_HARNESSES = ("claude-code", "antigravity")


@dataclass(frozen=True)
class ControlContext:
    control: Any
    state_root: Path
    ledger: Path | None
    workspace: Path


def _first_file(paths) -> Path | None:
    return next((path for path in paths if path is not None and path.is_file()), None)


def _ledger_path(explicit: Path | None, workspace: Path) -> Path | None:
    if explicit is not None:
        return explicit
    starlotus = os.environ.get("STARLOTUS_PRIME_LEDGER")
    hermes = os.environ.get("HERMES_PRIME_LEDGER")
    return _first_file((
        Path(starlotus) if starlotus else None,
        Path(hermes) if hermes else None,
        Path.home() / ".hermes" / "state" / "prime" / "jobs.sqlite3",
        workspace / ".hermes" / "state" / "prime" / "jobs.sqlite3",
    ))


def build_context(args) -> ControlContext:
    from prime_bridge.job_ledger import JobLedger
    from prime_bridge.orca_control import OrcaControl
    from prime_bridge.orchestration_switch import (
        OrchestrationSwitch, default_state_path,
    )
    from prime_bridge.parallel_provider import ParallelProviderCatalog

    workspace = Path(args.workspace or ROOT.parent).resolve()
    state_root = Path(args.state_root or default_state_path().parent).resolve()
    ledger_path = _ledger_path(args.ledger, workspace)
    switch = OrchestrationSwitch(state_root)
    catalog = ParallelProviderCatalog.load(
        Path(args.provider_catalog or ROOT / "config/parallel-worker-providers.json")
    )
    provider = None
    if ledger_path is not None and ledger_path.is_file():
        ledger = JobLedger(ledger_path, (workspace,))
        provider = catalog.build_service(
            "orca", ledger=ledger, allowed_roots=(workspace,), root=ROOT,
            switch_path=switch.path,
        ).provider
    return ControlContext(
        control=OrcaControl(
            switch, provider=provider,
            provider_registered="orca" in catalog.specs,
        ),
        state_root=state_root, ledger=ledger_path, workspace=workspace,
    )


def _targets(args) -> tuple[str, ...]:
    if args.harness:
        requested = set(args.harness)
        return tuple(name for name in UNIVERSAL_HARNESS_REGISTRY if name in requested)
    if args.all_harnesses:
        return UNIVERSAL_HARNESS_REGISTRY
    return PRIORITY_HARNESSES


def _action(harness: str, desired: str, runtime: dict[str, Any],
            probe: dict[str, Any] | None, *, deferred: bool) -> str:
    if deferred:
        return "Deferred by rollout policy; no action required."
    if desired != "full":
        return f"python scripts/orca-control.py on --harness {harness}"
    if runtime.get("qualification") != "production":
        if probe and probe.get("reason") == "HARNESS_EXECUTABLE_MISSING":
            return (
                f"Install or enable the {harness} executable, then run: "
                f"python scripts/orca-control.py doctor --harness {harness}"
            )
        return (
            "From <source-runtime-root> with that root on PYTHONPATH, run "
            "governed A/B qualification: python "
            f"scripts/qualify-orca-coding.py --harness {harness} "
            "--native-baseline <verified-baseline.json> --promote-registry"
        )
    if probe and probe.get("reason") == "HARNESS_EXECUTABLE_MISSING":
        return (
            f"Install or enable the {harness} executable, then run: "
            f"python scripts/orca-control.py doctor --harness {harness}"
        )
    if probe and probe.get("status") != "READY":
        return f"Restore Orca runtime, then run: python scripts/orca-control.py doctor --harness {harness}"
    if runtime.get("runtime_ready") != "READY":
        return f"Run: python scripts/orca-control.py doctor --harness {harness}"
    return "Ready; no action required."


def readiness_report(context: ControlContext, targets: tuple[str, ...],
                     *, command: str, operation=None) -> dict[str, Any]:
    snapshot = context.control.status(targets)
    runtime = snapshot.get("runtime", {})
    runtime_rows = runtime.get("harnesses", {}) if isinstance(runtime, dict) else {}
    switch_rows = snapshot.get("features", {}).get("orca", {}).get("harnesses", {})
    rows = []
    active = 0
    considered = 0
    for harness in targets:
        desired = switch_rows.get(harness, "unknown")
        row = dict(runtime_rows.get(harness, {}))
        deferred = harness in DEFERRED_HARNESSES
        probe = None
        if (not deferred and desired == "full"
                and context.control.provider is not None):
            try:
                probe = dict(context.control.provider.probe(harness))
            except Exception as exc:
                probe = {"status": "BLOCKED", "reason": type(exc).__name__}
        ready = (
            not deferred and desired == "full"
            and row.get("qualification") == "production"
            and row.get("runtime_ready") == "READY"
            and probe is not None and probe.get("status") == "READY"
        )
        state = "DEFERRED" if deferred else "ACTIVE" if ready else "BLOCKED"
        if not deferred:
            considered += 1
            active += int(ready)
        rows.append({
            "harness": harness,
            "switch": desired,
            "runtime": (
                probe.get("status") if probe is not None
                else row.get("runtime_ready", runtime.get("runtime_ready", "NOT_CONNECTED"))
            ),
            "qualification": row.get("qualification", "unknown"),
            "state": state,
            "action": _action(harness, desired, row, probe, deferred=deferred),
        })
    overall = (
        "ACTIVE" if considered and active == considered
        else "PARTIAL" if active
        else "BLOCKED"
    )
    return {
        "command": command,
        "status": overall,
        "priority_harnesses": list(PRIORITY_HARNESSES),
        "deferred_harnesses": list(DEFERRED_HARNESSES),
        "rows": rows,
        "paths": {
            "state": str(context.state_root),
            "ledger": str(context.ledger) if context.ledger else "not found",
            "workspace": str(context.workspace),
        },
        "operation": operation,
    }


def _print_human(report: dict[str, Any]) -> None:
    print(f"Orca {report['command']} readiness: {report['status']}")
    operation = report.get("operation")
    if operation:
        detail = f"Command result: {operation.get('result', 'UNKNOWN')}"
        drain = operation.get("drain")
        if drain:
            detail += (
                f"; drain={drain.get('status', 'UNKNOWN')}"
                f"; remaining={drain.get('remaining', 'UNKNOWN')}"
            )
        print(detail)
    print("Harness       Switch      Runtime       Qualification  State     Next action")
    for row in report["rows"]:
        print(
            f"{row['harness']:<13} {row['switch']:<11} {row['runtime']:<13} "
            f"{row['qualification']:<14} {row['state']:<9} {row['action']}"
        )
    print("Deferred: " + ", ".join(report["deferred_harnesses"]))


def _read_record(path, limit):
    if path.is_symlink() or not path.is_file():
        raise FileNotFoundError
    with path.open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit:
        raise ValueError
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError
    return raw, value


def _inspect(args, harness):
    """Explain mismatches without loading keys or claiming permission to dispatch."""
    override = os.environ.get("STARLOTUS_ORCA_CODING_QUALIFICATION")
    path = args.qualification or (Path(override) if override else
                                  ROOT / ".state/orca-coding/qualification.json")
    try:
        _, document = _read_record(path, 262144)
    except FileNotFoundError:
        return "MISSING", "Choose the qualification file for this host and lane."
    except (ValueError, OSError, RecursionError):
        return "UNREADABLE", "Check file access, size and JSON syntax."
    records = document.get("records")
    if (document.get("provider") != "orca" or document.get("schema_version") != "1.1"
            or not isinstance(records, dict)):
        return "INVALID_FORMAT", "Export a current Orca qualification from the host."
    if not re.fullmatch("[a-f0-9]{64}", str(document.get("authority_hmac_sha256", ""))):
        return "SIGNATURE_MISSING_OR_INVALID", "Obtain a signed qualification from the host."
    row = records.get(harness)
    if not isinstance(row, dict):
        return "HARNESS_MISSING", "Qualify this harness on the intended execution machine."
    machine = os.environ.get("STARLOTUS_ORCA_EXECUTION_MACHINE", "").strip()
    if machine and row.get("execution_machine") != machine:
        return "HOST_MISMATCH", "Select the record for the machine running the workers."
    if args.route_sha256 and row.get("route_sha256") != args.route_sha256:
        return "ROUTE_MISMATCH", "Check the active profile and model route."
    if args.contract_sha256 and row.get("qualification_contract_sha256") != args.contract_sha256:
        return "CONTRACT_MISMATCH", "Repeat qualification with the current worker code."
    try:
        stamp = datetime.fromisoformat(row["qualified_at"].replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp > datetime.now(timezone.utc):
            raise ValueError
        if (row["status"] != "qualified" or row["harness"] != harness
                or row["validity"] != "until_material_change"
                or row["automatic_dispatch_authorized"] is not True
                or row["adapter_launch"] not in ("terminal", "native")
                or any(type(row[k]) is not int or row[k] < minimum for k, minimum in
                       (("sample_count", 2), ("native_successes", 1),
                        ("orca_successes", 1), ("max_parallel", 2)))
                or type(row["quality_regressions"]) is not int or row["quality_regressions"] != 0
                or type(row["wall_time_ratio"]) not in (int, float)
                or not 0 < row["wall_time_ratio"] < float("inf")
                or any(not re.fullmatch("[0-9a-f]{64}", str(row[k])) for k in
                       ("route_sha256", "qualification_contract_sha256", "adapter_sha256",
                        "orca_executable_sha256", "evidence_sha256"))):
            raise ValueError
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        return "RECORD_INVALID", "Check the clock and repeat the two-worker trial."
    if args.evidence:
        try:
            raw, evidence = _read_record(args.evidence, 1048576)
        except (OSError, ValueError, RecursionError):
            return "EVIDENCE_UNREADABLE", "Check the benchmark evidence file."
        if (hashlib.sha256(raw).hexdigest() != row["evidence_sha256"]
                or evidence.get("kind") != "real-coding-ab" or evidence.get("qualified") is not True
                or evidence.get("harness") != harness
                or evidence.get("route_sha256") != row["route_sha256"]):
            return "EVIDENCE_MISMATCH", "Use the matching result from the same trial."
        if args.model and args.model != evidence.get("model"):
            return "MODEL_MISMATCH", "Choose the result for the active worker model."
    if row["wall_time_ratio"] < 1:
        return "SLOWER", "The parallel trial was slower. Check the host speed policy."
    return "HOST_CHECK_REQUIRED", "Verify the signature, runtime and grant on the execution host."


def _offline_report(args, targets, reason):
    rows = []
    for harness in targets:
        code, action = _inspect(args, harness)
        rows.append({"harness": harness, "reason": code, "action": action})
    if args.json:
        print(json.dumps({"status": "BLOCKED", "runtime": reason, "changed": False,
                          "signature_verified": False, "rows": rows}, sort_keys=True))
    else:
        print("Orca readiness unverified.", reason)
        print("Offline inspection cannot verify signatures or authorize dispatch.")
        for row in rows:
            print(row["harness"], row["reason"], row["action"])
    return 2


def main(argv=None, *, context_factory=build_context) -> int:
    parser = argparse.ArgumentParser(
        description="One safe front door for Orca activation and readiness.",
    )
    parser.add_argument("command", choices=("status", "on", "off", "doctor"))
    parser.add_argument("--harness", action="append", choices=UNIVERSAL_HARNESS_REGISTRY)
    parser.add_argument("--all-harnesses", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--state-root", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--ledger", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--workspace", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--provider-catalog", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--offline", action="store_true", help="Inspect records without runtime access.")
    parser.add_argument("--qualification", type=Path, help="Qualification JSON for offline inspection.")
    parser.add_argument("--evidence", type=Path, help="Matching benchmark JSON.")
    parser.add_argument("--model", help="Expected model in benchmark evidence.")
    parser.add_argument("--route-sha256", help="Expected model route fingerprint.")
    parser.add_argument("--contract-sha256", help="Expected qualification contract fingerprint.")
    args = parser.parse_args(argv)
    if args.harness and args.all_harnesses:
        parser.error("--harness and --all-harnesses are mutually exclusive")
    targets = _targets(args)
    if args.model and not args.evidence:
        parser.error("--model requires --evidence")
    if any((args.offline, args.qualification, args.evidence, args.route_sha256, args.contract_sha256)):
        if args.command != "doctor":
            parser.error("Use doctor for offline checks")
        return _offline_report(args, targets, "OFFLINE")
    try:
        context = context_factory(args)
    except (ImportError, FileNotFoundError):
        return _offline_report(args, targets, "RUNTIME_MISSING")
    operation = None
    if args.command == "on":
        enabled = tuple(name for name in targets if name not in DEFERRED_HARNESSES)
        operation = context.control.set("full", enabled) if enabled else {
            "changed": False, "result": "DEFERRED",
        }
    elif args.command == "off":
        operation = context.control.set("off", targets)
    report = readiness_report(
        context, targets, command=args.command, operation=operation,
    )
    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        _print_human(report)
    if args.command == "off":
        return 0 if operation and operation.get("result") in {
            "ACTIVE", "INACTIVE", "PARTIAL",
        } else 2
    if args.command in {"status", "doctor"}:
        return 0
    return 0 if report["status"] == "ACTIVE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
