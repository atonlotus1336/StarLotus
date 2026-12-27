"""Summarize pytest JUnit without publishing captured output or tracebacks."""
import argparse
from collections import Counter
import json
from pathlib import Path
import xml.etree.ElementTree as ET

HOSTS = {
    "codex": {"test_codex_app_server": "app server"},
    "pi": {"test_pi_session[False]": "SDK", "test_pi_session[True]": "SDK"},
    "hermes": {"test_hermes_registry[hermes]": "registry"},
    "moa": {"test_hermes_registry[moa]": "shared registry"},
    "claude-code": {"test_scripted_model_with_live_cli[claude-code-CLAUDE]": "scripted CLI",
                    "test_claude_pre_tool_evidence": "pre-tool hook"},
    "opencode": {"test_scripted_model_with_live_cli[opencode-OPENCODE]": "scripted CLI"},
    "antigravity": {"test_antigravity_lists_managed_entry": "discovery"},
    "cursor": {},
}


def report(path, contracts):
    counts = Counter(dict.fromkeys(("passed", "skipped", "failed", "error"), 0))
    skips = Counter()
    results = {}
    for case in ET.parse(path).iter("testcase") if path.is_file() else ():
        tag = next((s for s in ("error", "failure", "skipped") if case.find(s) is not None), "passed")
        state = "failed" if tag == "failure" else tag
        counts[state] += 1
        if state == "skipped":
            skips[case.find(state).get("message", "unspecified")] += 1
        if case.get("classname", "").split(".")[-1] == "test_local_integrations":
            results[case.get("name")] = state
    hosts = {}
    for host, tests in HOSTS.items():
        checks = [{"test": key, "scope": scope, "result": results.get(key, "unavailable")}
                  for key, scope in tests.items()]
        states = {c["result"] for c in checks}
        status = ("failed" if states.intersection({"error", "failed"}) else
                  "live host passed" if states == {"passed"} else "partial" if "passed" in states
                  else "host unavailable/skipped")
        if status == "live host passed" and host == "antigravity":
            status = "discovery passed"
        hosts[host] = {"runtime": status, "checks": checks}
    return {"tests": sum(counts.values()), "counts": dict(counts), "skipped": dict(skips),
            "junit_present": path.is_file(), "protocol_contract": contracts, "hosts": hosts,
            "scope": "Runtime status covers only listed checks. No model or enforcement qualification."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xml", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--contracts", default="unknown", choices=["success", "failure", "skipped", "cancelled"])
    args = parser.parse_args()
    result = report(args.xml, args.contracts)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(json.dumps(result["counts"]))
    if not result["tests"]:
        raise SystemExit("No JUnit results available")
