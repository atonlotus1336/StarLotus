"""Run an offline StarLotus trial with a disposable configuration and index."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import platform
import sqlite3
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "modules/marm"), str(ROOT / "modules/orchestration-core")]
from installer.lib.native import register
from index import build
from starlotus_core.stdio import ProjectTools


@contextmanager
def attached(root):
    """Share the same install and rollback checks with the full demo."""
    config = root / "config.toml"
    original = b'# Existing preference\n'
    with config.open("xb") as out:
        out.write(original)
    state = root / "private"
    state.mkdir(mode=0o700)
    database = state / "fern.db"
    build(database, "Fern", [ROOT / "modules/marm/example.json"])
    args = ("codex", config, state, database, "Fern")
    receipt = register("attach", *args, apply=True)
    try:
        tools = ProjectTools(database, "Fern")
        entry = tomllib.loads(config.read_text(encoding="utf8"))["mcp_servers"]["starlotus"]
        if (not receipt["changed"] or sorted(receipt["tools"]) != sorted(tools.names)
                or (entry["command"], *entry["args"]) != tools.command):
            raise ValueError("registration mismatch")
        yield database, tools
    finally:
        register("detach", *args, apply=True)
        if config.read_bytes() != original:
            raise ValueError("settings restoration failed")


def trial():
    report = dict(trial=1, os=platform.system(), python=platform.python_version(),
                  sqlite=sqlite3.sqlite_version, passed=[], status="FAIL")
    try:
        with tempfile.TemporaryDirectory(prefix="StarLotus trial ") as temp:
            report["step"] = "index, register and discover"
            with attached(Path(temp).resolve()) as (_, tools):
                report["passed"].append(report["step"])
                report["step"] = "search and verify citation"
                hits = tools.call("star_search", {"query": "spreadsheets"})
                digest = hashlib.sha256((ROOT / "modules/marm/example.json").read_bytes()).hexdigest()
                if not hits or hits[0]["id"] != "D-17" or hits[0]["sha256"] != digest:
                    raise ValueError("citation")
                report["passed"].append(report["step"])
                report["step"] = "follow two links"
                paths = tools.call("star_path", {"start": "Fern", "predicates": ["uses", "owned_by"]})
                if not paths or [r["id"] for r in paths[0]] != ["G1", "G2"] or paths[0][-1]["object"] != "Data team":
                    raise ValueError("path")
                report["passed"].append(report["step"])
                report["step"] = "reject missing evidence"
                if tools.call("star_search", {"query": "absentword93"}):
                    raise ValueError("unexpected match")
                report["passed"].append(report["step"])
                report["step"] = "restore original bytes and clean up"
        report["passed"].append(report.pop("step"))
        report["status"] = "PASS"
    except Exception as exc:
        report["error_type"] = type(exc).__name__
    return report


if __name__ == "__main__":
    result = trial()
    print(json.dumps(result, indent=2))
    raise SystemExit(result["status"] != "PASS")
