"""Offline catalog demonstrations. Run from the root with python -B installer/lib/demo_cases.py."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts

# The public catalog supplies labels, never executable commands.
FIXTURES = {"memoryweaver", "memory-digest", "recipe-miner", "practice-loop", "marm",
            "adaptive-communication"}
SCRIPTS = {
    "session-continuity": "session-continuity/continuity.py --self-test",
    "knowledge-graph": "knowledge-graph/graph.py --self-test",
    "writing-standard": "writing-standard/slop-lint.py --selftest",
    "guards": "guards/test-dry-run-gate.py",
    "orchestration-core": "orchestration-core/verify-core.py --selftest",
    "prime-omp": "prime-omp/verify-prime-omp-contract.py --selftest",
    "execution-providers": "execution-providers/providers.py --self-test",
    "profile-manager": "profile-manager/profiles.py --self-test",
    "worker-transport": "worker-transport/demo.py",
    "messaging": "messaging/telegram-adapter.py --selftest",
    "topology": "topology/configure-topology.py --selftest",
    "live-operations": "live-operations/monitor.py --self-test",
    "project-extensions": "project-extensions/extensions.py --self-test",
    "maintenance": "verified-maintenance/run-verified-maintenance.py --selftest",
    "adapter-sdk": "adapter-sdk/verify-adapter-sdk.py --selftest",
    "learning-hooks": "learning-hooks/lessons.py --self-test",
    "reply-register": "adaptive-communication/verify.py",
    "execution-efficiency": "execution-efficiency/efficiency.py --self-test",
    "verified-execution": "verified-execution/verify.py --self-test",
    "performance-runtime": "performance-runtime/runtime.py --self-test",
    "execution-inspector": "execution-inspector/inspector.py --self-test",
    "change-preview": "change-preview/preview.py --self-test",
    "project-review": "project-review/review.py --self-test",
}
TESTS = {
    "review": ("review_enforcement", "typed_facts_require_complete_s0_evidence",
               "invalid_transport_result_cannot_pass"),
    "goalposts": ("goalposts", "usability_blocks_success_despite_other_perfect_scores",
                  "stale_source_or_artifact_invalidates_evidence"),
    "execution-router": ("governance_routing", "discussion_quotes_and_negation_do_not_activate_t4",
                         "explicit_autonomous_intent_selects_t4"),
    "token-compute": ("token_compute_activation", "activation_update_has_content_addressed_rollback",
                      "policy_rejects_enforced_stop_and_weakened_safety"),
    "parallel": ("additive_parallel", "adaptive_v2_packet_conflicts_cover_case_directory_root_resource_and_alias"),
    "orca": ("additive_parallel", "mutating_orca_and_parallel_limit_profiles_fail_closed"),
    "installer": ("integrate", "preview_and_invalid_selections", "modular_lifecycle"),
    "protocol": ("orchestration_protocol", "envelope_schema_is_valid_and_accepts_positive_fixtures",
                 "unknown_top_level_field_fails_closed"),
    "adapters": ("codex_claude_moa_adapters", "adapter_passes_provider_free_conformance",
                 "adapter_is_translation_only"),
    "conformance": ("conformance_kit", "fake_harness_exercises_every_operation_provider_free",
                    "fail_closed_mutations_are_all_rejected"),
}

# Use the card's acceptance prompt for the remaining manual step.
MANUAL = {
    "constitution": "Compare a stale pass note with a fresh failed check during a read-only review.",
    "methodology": "Draft a handoff after checking one of two requested platforms.",
    "master-index": "Look up terminology review, deployment and photo resizing in the sample table.",
    "icm": "Follow START.md to the review rule and draft. Check the CSV and PDF claims.",
    "retrieval-playbook": "Ask for the current installer version with a retrieval service offline.",
    "reasoning-effort": "Compare a typo correction with migrating shared data.",
    "reasoning-shapes": "Apply one supplied method to two conflicting status reports.",
    "caveman": "Shorten a partial build report with the second platform still pending.",
    "humanizer": "Rewrite a forecast that says delivery is possible but unconfirmed.",
    "n8n": "Inspect the workflow template without enabling credentials or triggers.",
}
UNAVAILABLE = {
    "ontology": "Design reference only. No standalone ontology implementation is claimed.",
    "rag-orchestrator": "Requires a separately configured retrieval service.",
    "herdr": "Requires a separately qualified reviewer host.",
}

# Descriptions state the bounds of the local test, even when the card asks for more.
SCOPE = {
    "session-continuity": "Exercise the handoff and claim rules on local sample files.",
    "knowledge-graph": "Compare a complete ownership chain with one missing G2.",
    "writing-standard": "Run the linter's positive and negative examples.",
    "guards": "Feed synthetic tool requests to the dry-run policy hook.",
    "review": "Check evidence requirements and refuse invalid reviewer output.",
    "goalposts": "Require usability and invalidate stale evidence.",
    "orchestration-core": "Run the core's provider-free operation checks.",
    "execution-router": "Distinguish quoted autonomy requests from explicit intent.",
    "prime-omp": "Check the portable policy contract only. No worker launch.",
    "execution-providers": "Exercise simulated provider lifecycle decisions.",
    "profile-manager": "Exercise profile controls against disposable fixtures.",
    "token-compute": "Check rollback evidence and refusal of weakened policy.",
    "parallel": "Separate conflicting and independent work packets.",
    "orca": "Reject unsafe parallel limits and completion authority in a local profile.",
    "worker-transport": "Run one approved script, check the change and read usage via local MCP.",
    "messaging": "Parse synthetic messages and reject an unknown sender without sending.",
    "topology": "Exercise topology configuration locally without remote enrollment.",
    "live-operations": "Use the monitor's offline incident and recovery scenarios.",
    "project-extensions": "Exercise project checks on temporary inputs.",
    "maintenance": "Stop the maintenance fixture when its backup command fails.",
    "installer": "Preview and exercise the modular lifecycle in disposable projects.",
    "protocol": "Accept valid envelopes and reject unknown fields.",
    "adapter-sdk": "Check the local adapter contract and operation translations.",
    "adapters": "Check reference translations for Codex, Claude Code and MOA.",
    "conformance": "Run a fake harness and reject mutated fixtures.",
    "learning-hooks": "Exercise the lesson hook on supported and excluded inputs.",
    "reply-register": "Check register selection, settings and off mode.",
    "execution-efficiency": "Exercise the context and reply budget planner.",
    "verified-execution": "Check proposed text against independent rules.",
    "performance-runtime": "Exercise the reusable local checker against its fixture.",
    "execution-inspector": "Check local observations and disabled tracing.",
    "change-preview": "Exercise the proposed edit and stale input checks.",
    "project-review": "Exercise local edit decisions, backups and rollback.",
}


def environment(home):
    keys = ("PATH", "WINDIR", "SYSTEMROOT", "COMSPEC", "PATHEXT", "SYSTEMDRIVE",
            "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "LANG")
    env = {key: os.environ[key] for key in keys if key in os.environ}
    for key in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TMPDIR",
                "XDG_CONFIG_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME"):
        env[key] = str(home)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", PYTHONNOUSERSITE="1",
               PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    # Preserve explicitly supplied absolute dependency folders, never a relative project path.
    paths = [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if Path(p).is_absolute()]
    if paths:
        env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


def command(key, home):
    if key in FIXTURES:
        return [str(Path(__file__).with_name("demo_fixtures.py").resolve()), key]
    if key in SCRIPTS:
        return ("modules/" + SCRIPTS[key]).split()
    module, *names = TESTS[key]
    return ["-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml", str(home / "results.xml"),
            *(f"installer/tests/test_{module}.py::test_{case}" for case in names)]


def check_output(key, result, home):
    if result.returncode:
        raise ValueError(f"demo exited with code {result.returncode}")
    if key in TESTS:
        cases = ET.parse(home / "results.xml").findall(".//testcase")
        if not cases or any(t.find(tag) is not None for t in cases for tag in ("failure", "skipped", "error")):
            raise ValueError("missing, skipped or unsuccessful checks")
        return f"Selected checks passed ({len(cases)}). " + SCOPE[key]
    if key in FIXTURES:
        if not result.stdout.strip():
            raise ValueError("no fixture result")
        return result.stdout.decode("utf8").strip()
    if key == "worker-transport":
        event = json.loads(result.stdout)
        if not (event["source_unchanged"] and event["replay_refused"] and
                event["verification"]["check_passed"] and not event["verification"]["import_authorized"]):
            raise ValueError("incomplete worker evidence")
        return "One grant, replay refused, original source unchanged. " + SCOPE[key]
    text = result.stdout.decode("utf8", "replace").strip()
    if key in {"topology", "maintenance", "prime-omp", "messaging"}:
        output = json.loads(text)
        if not (output["cases"] > 0 and output["failures"] in (0, [])):
            raise ValueError("incomplete fixture run")
        return f"Fixture cases passed ({output['cases']}). " + SCOPE[key]
    if key == "reply-register":
        summary = result.stderr.decode("utf8", "replace").strip()
        if not (re.search(r"Ran [1-9][0-9]* tests", summary) and summary.endswith("OK")):
            raise ValueError("incomplete register checks")
    elif key == "guards":
        if not re.search(r"[1-9][0-9]* passed, 0 failed$", text):
            raise ValueError("missing guard summary")
        return text.splitlines()[-1] + ". " + SCOPE[key]
    elif key == "project-extensions":
        if json.loads(text)["self_test"] != "PASS":
            raise ValueError("extension check failed")
    elif not text.startswith("PASS") or (key == "writing-standard" and not text.endswith("\n0 failures")):
        raise ValueError("missing success marker")
    return "Self-test passed. " + SCOPE[key]


def stage(data, key, home):
    chosen = parts.select(data, [key])
    payload = parts.archive(parts.assemble(ROOT, data, chosen))
    with ZipFile(io.BytesIO(payload)) as archive:
        archive.extractall(home)
    root = home / "starlotus-parts"
    selection = json.loads((root / "selection.json").read_bytes())
    if selection["parts"] != [p["id"] for p in chosen]:
        raise ValueError("dependency selection mismatch")
    for name, expected in selection["sha256"].items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError("archive integrity mismatch")
    return root, hashlib.sha256(payload).hexdigest()


def demonstrate(data, entry, verbose=False):
    key = entry["id"]
    row = dict(id=key, name=entry["name"], guide=entry["card"], delivery=entry["delivery"],
               acceptance=entry["acceptance"], host_verified=False, status="failed")
    try:
        with tempfile.TemporaryDirectory(prefix="star-demo-") as raw:
            home = Path(raw)
            cwd = ROOT
            if entry["pack_files"]:
                cwd, row["pack_sha256"] = stage(data, key, home)
            if key in MANUAL:
                return dict(row, status="manual", detail=MANUAL[key])
            if key in UNAVAILABLE:
                return dict(row, status="external" if entry["kind"] == "External" else "design",
                            detail=UNAVAILABLE[key])
            args = command(key, home)
            row["scope"] = "pack" if cwd != ROOT else "kit"
            process = subprocess.run([sys.executable, "-B", *args], cwd=cwd, env=environment(home),
                                     stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
            if verbose:
                print((process.stdout + process.stderr).decode("utf8", "replace"), file=sys.stderr)
            row["exit_code"] = process.returncode
            row["detail"] = check_output(key, process, home)
            row["status"] = "local-pass"
    except Exception as error:
        if verbose:
            print(f"{key}: {error}", file=sys.stderr)
        row["detail"] = f"{type(error).__name__}. Rerun {key} with --verbose for local diagnostics."
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--report", type=Path, help="write a new JSON file without replacing existing data")
    args = parser.parse_args(argv)
    data = parts.catalog()
    catalog = {p["id"]: p for p in data["parts"]}
    routes = [*SCRIPTS, *FIXTURES, *TESTS, *MANUAL, *UNAVAILABLE]
    if len(routes) != len(data["parts"]) or set(routes) != set(catalog) or len(catalog) != len(routes):
        parser.error("catalog and demo coverage differ")
    if sum([args.all, args.list, bool(args.ids)]) != 1 or (args.list and args.report):
        parser.error("choose part IDs, --all or --list")
    if not set(args.ids) <= set(catalog):
        parser.error("unknown part ID, use --list")
    if args.report and (args.report.exists() or args.report.is_symlink() or not args.report.parent.is_dir()):
        parser.error("choose an unused report name in an existing directory")
    if args.list:
        for key, part in catalog.items():
            print(key, part["name"], part["delivery"], sep=" | ")
        return 0
    rows = []
    for key in dict.fromkeys(args.ids or catalog):
        item = demonstrate(data, catalog[key], args.verbose)
        rows.append(item)
        print(key, item["status"], item["detail"], sep=" | ", flush=True)
        if item["status"] != "local-pass":
            print("  ", item["guide"], item["acceptance"], flush=True)
    totals = {s: sum(r["status"] == s for r in rows)
              for s in ("local-pass", "manual", "design", "external", "failed")}
    report = {"schema": 1, "python": platform.python_version(), "platform": sys.platform,
              "catalog_sha256": hashlib.sha256((ROOT / parts.REGISTRY).read_bytes()).hexdigest(),
              "totals": totals, "parts": rows}
    print(json.dumps(totals))
    if args.report:
        with args.report.open("x", encoding="utf8", newline="\n") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
    return 1 if totals["failed"] else (0 if totals["local-pass"] else 2)


if __name__ == "__main__":
    raise SystemExit(main())
