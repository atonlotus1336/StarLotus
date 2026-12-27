"""Freeze and review host-supplied test evidence. Never execute patches or recorded commands."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from decisions import verify, unique, require


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True, sort_keys=True,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def sha(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()


def exact(value, names):
    require(type(value) is dict and set(value) == set(names.split()), "unexpected record fields")


def label(value):
    require(type(value) is str and value.strip(), "expected nonempty text")
    return value


def freeze(data):
    exact(data, "issue base command before")
    label(data["issue"])
    label(data["command"])
    require(re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", label(data["base"])), "invalid source digest")
    verify(data["before"], data["before"])
    return digest(data)


def inspect(plan, expected, attempt):
    require(freeze(plan) == expected, "frozen baseline changed")
    exact(attempt, "plan diff retrieval guard run")
    require(attempt["plan"] == expected, "unmatched plan")
    patch = label(attempt["diff"])
    require(patch.startswith(("--- ", "diff --git ")) and "\n+++ " in patch and "\n@@ " in patch,
            "expected a unified diff")
    patch_hash = sha(patch)
    require(type(attempt["retrieval"]) is list, "expected a list of citations")
    for hit in attempt["retrieval"]:
        exact(hit, "id sha256")
        label(hit["id"])
        require(re.fullmatch("[0-9a-f]{64}", label(hit["sha256"])), "invalid evidence digest")
    guard = attempt["guard"]
    exact(guard, "decision detail patch")
    require(guard["patch"] == patch_hash and guard["decision"] in
            ("no_match", "allow", "ask", "deny", "absent"), "invalid guard receipt")
    label(guard["detail"])
    run = attempt["run"]
    if run is None:
        return dict(accepted=False, reason="untested", regressions=None, feedback=None)
    exact(run, "patch command after log")
    require(run["patch"] == patch_hash and run["command"] == plan["command"], "different test input")
    label(run["log"])
    verdict = verify(plan["before"], run["after"])
    passed = verdict["accepted"]
    clear = guard["decision"] in ("allow", "no_match")
    verdict.update(accepted=passed and clear, tests_passed=passed,
                   reason="guard_hold" if not clear else "verified" if passed else "test_failure",
                   feedback=(verdict["regressions"] + verdict["unresolved"])[:1] if clear else None)
    return verdict


def review(bundle, expected):
    """A single retry must name the exact failed attempt. Never retry around a guard hold."""
    exact(bundle, "plan attempts")
    rows = bundle["attempts"]
    require(type(rows) is list and 1 <= len(rows) <= 2, "one proposal and at most one retry")
    reports = []
    previous = None
    for item in rows:
        exact(item, "previous attempt")
        exact(item["attempt"], "plan diff retrieval guard run")
        require(item["previous"] == previous, "broken retry chain")
        if reports:
            require(reports[-1]["reason"] == "test_failure", "retry requires failed checks")
            require(item["attempt"]["diff"] != rows[0]["attempt"]["diff"], "unchanged retry")
        result = inspect(bundle["plan"], expected, item["attempt"])
        previous = digest(item)
        reports.append(dict(result, receipt=previous))
    return dict(accepted=reports[-1]["accepted"], attempts=reports, bundle=digest(bundle))


def record(path, bundle, expected):
    result = review(bundle, expected)
    with path.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(dict(evidence=bundle, result=result), stream, indent=2, allow_nan=False)
        stream.write("\n")
    return result


def replay(saved, expected, receipt):
    exact(saved, "evidence result")
    result = review(saved["evidence"], expected)
    require(result["bundle"] == receipt and digest(result) == digest(saved["result"]),
            "evidence or decision changed")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for name in ("freeze", "record", "replay"):
        cmd = commands.add_parser(name)
        cmd.add_argument("input", type=Path)
        if name != "freeze":
            cmd.add_argument("frozen_sha256")
        if name == "record":
            cmd.add_argument("output", type=Path)
        if name == "replay":
            cmd.add_argument("bundle_sha256")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if args.mode == "freeze":
        print(freeze(data))
        return
    if args.mode == "record":
        result = record(args.output, data, args.frozen_sha256)
    else:
        result = replay(data, args.frozen_sha256, args.bundle_sha256)
    print(json.dumps(result, indent=2))
    if not result["accepted"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
