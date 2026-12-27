"""Build or validate a standalone StarLotus review bundle. Local files only."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "LICENSE", "THIRD-PARTY-NOTICES.md", "PRIVATE-DISTRIBUTION.md",
    "docs/INDEPENDENT-TRIAL.md", "docs/REPAIR-LOOP.md", "docs/LOCAL-INTEGRATIONS.md",
    "tools/replication-kit.py", "installer/lib/trial.py", "installer/lib/native.py",
    "modules/adapters/native_server.py", "modules/adapters/native_pi.ts",
    "modules/marm/index.py", "modules/marm/marm.py", "modules/marm/context.py", "modules/marm/example.json",
    "modules/orchestration-core/starlotus_core/stdio.py", "modules/orchestration-core/starlotus_core/errors.py",
    "modules/worker-transport/worker_port/mcp.py",
    "modules/benchmarks/paired.py", "modules/benchmarks/decisions.py",
    "modules/benchmarks/repair_trial.py", "modules/benchmarks/repair_cases.json",
    "modules/benchmarks/repair_loop.py", "modules/benchmarks/loop-qwen.jsonl",
    "modules/benchmarks/repair_review.py", "modules/benchmarks/field_sessions.py",
)
START = """# Independent review

Compare the ZIP SHA-256 with the sender's separate digest before extraction.
Review these sources before executing them. This subset needs Python 3.11+
with SQLite FTS5. No models, accounts, installs or network calls are needed.

[PowerShell or bash] From this folder run

    python -I -S -B tools/replication-kit.py check ../result.json

This runs the disposable installation trial and replays recorded proposals.
Preserve the JSON on failure. Inspect it before sending it privately. Include
elapsed setup time, prior exposure and any assistance in your separate notes.
No results are uploaded. The ledger and capture commands in the guides are
optional. They require independent observations or local weights. Some links
and the upstream case study refer to the full repository.

See [review instructions](docs/INDEPENDENT-TRIAL.md) and [protocol](docs/REPAIR-LOOP.md).
"""
RUNS = ("installer/lib/trial.py", "modules/benchmarks/repair_loop.py")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def sources(root):
    content = {}
    for path in FILES:
        file = root / path
        if file.resolve() != root.resolve() / path:
            raise ValueError("linked input")
        content[path] = file.read_bytes()
    # Label references outside this subset without creating broken links.
    for page in ("docs/INDEPENDENT-TRIAL.md", "docs/REPAIR-LOOP.md", "docs/LOCAL-INTEGRATIONS.md"):
        body = content[page].decode("utf8")
        for name in ("BLIND-REPAIRS.md", "REPAIR-DECISIONS.md", "PAIRED-ISSUES.md", "AUTOMATIC-CONTEXT.md"):
            pattern = r"\[([^\]]+)\]\(" + re.escape(name) + r"(?:#[^)]*)?\)"
            body = re.sub(pattern, lambda m: m[1] + " (full checkout, docs/" + name + ")", body)
        content[page] = body.encode()
    content["README.md"] = START.encode()
    content["modules/orchestration-core/starlotus_core/__init__.py"] = b""
    files = {path: sha(data) for path, data in content.items()}
    content["manifest.json"] = (json.dumps(files, indent=2, sort_keys=True) + "\n").encode()
    return content


def build(path, root=ROOT):
    contents = sources(root)
    with zipfile.ZipFile(path, "x") as archive:
        for name, data in sorted(contents.items()):
            entry = zipfile.ZipInfo("StarLotus/" + name, (2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return dict(zip_sha256=sha(path.read_bytes()), manifest_sha256=sha(contents["manifest.json"]))


def run_checks(root=ROOT):
    parts = sources(root)
    for name in ("manifest.json", "README.md", "modules/orchestration-core/starlotus_core/__init__.py"):
        if parts[name] != (root / name).read_bytes():
            raise ValueError("modified review bundle")
    result = dict(manifest_sha256=sha(parts["manifest.json"]), os=platform.system(),
                  python=platform.python_version(), checks=[])
    for name in RUNS:
        started = time.monotonic()
        try:
            proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(root / name)], cwd=root,
                                  timeout=120, capture_output=True)
            status = "pass" if proc.returncode == 0 else "failed"
            try:
                answer = json.loads(proc.stdout, object_pairs_hook=unique)
            except ValueError:
                status, answer = "failed", None
        except (subprocess.TimeoutExpired, OSError) as exc:
            status, answer = type(exc).__name__, None
        result["checks"].append(dict(name=name, status=status, result=answer,
                                     ms=round(1000 * (time.monotonic() - started))))
    return result


def audit(data, root=ROOT):
    # No files named in a returned record are opened or executed.
    if (set(data) != {"manifest_sha256", "os", "python", "checks"}
            or data["manifest_sha256"] != sha(sources(root)["manifest.json"])
            or not all(isinstance(data[k], str) and data[k].strip() for k in ("os", "python"))
            or not isinstance(data["checks"], list) or len(data["checks"]) != len(RUNS)):
        raise ValueError("unknown bundle or incomplete return")
    expected = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-S", "-B", str(root / RUNS[1])], timeout=120))
    for name, row in zip(RUNS, data["checks"], strict=True):
        if (set(row) != {"name", "status", "ms", "result"} or row["name"] != name
                or type(row["ms"]) is not int or row["ms"] < 0 or row["status"] != "pass"):
            raise ValueError("missing or failed observation")
        answer = row["result"]
        if name == RUNS[0]:
            if (not isinstance(answer, dict) or answer.get("status") != "PASS"
                    or answer.get("os") != data["os"] or answer.get("python") != data["python"]
                    or answer.get("passed") != ["index, register and discover", "search and verify citation",
                                                "follow two links", "reject missing evidence",
                                                "restore original bytes and clean up"]):
                raise ValueError("trial did not complete")
        elif json.dumps(answer, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("differing model replay")
    return {"consistent": True, "independence_verified": False, "fresh_inference": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("build", "check", "audit"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.operation == "build":
        print(json.dumps(build(args.path)))
    elif args.operation == "check":
        result = run_checks()
        with args.path.open("x", encoding="utf8") as stream:
            json.dump(result, stream, indent=2)
        print(json.dumps(audit(result)))
    else:
        print(json.dumps(audit(json.loads(args.path.read_bytes(), object_pairs_hook=unique))))


if __name__ == "__main__":
    main()
