"""One disposable workflow spanning native registration, MCP, persistent memory and tool use."""
import argparse
from pathlib import Path
import json
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "modules/marm"), str(ROOT / "modules/orchestration-core")]
from installer.lib.native import register
from index import build
from starlotus_core import OrchestrationCore


def envelope(operation, payload, session="sample"):
    return {"protocol_version": 2, "message_id": "demo-" + operation, "kind": "request",
            "operation": operation, "harness": {"name": "sample", "version": "1", "adapter_version": "2"},
            "session": {"id": session, "state": "active"}, "payload": payload}


def checked(core, operation, payload):
    result = core.handle(envelope(operation, payload))
    if result["kind"] != "response":
        raise ValueError(result["error"]["code"])
    return result["payload"]


def run(root):
    config = root / "config.toml"
    original = b'# Existing preference\n'
    config.write_bytes(original)
    state = root / "private"
    state.mkdir(mode=0o700)
    database = state / "fern.db"
    memory = state / "session.db"
    build(database, "Fern", [ROOT / "modules/marm/example.json"])
    args = ("codex", config, state, database, "Fern")
    attach = register("attach", *args, apply=True)
    core = OrchestrationCore.for_project(database, "Fern", memory_path=memory)
    try:
        connection = checked(core, "mcp.connect", dict(server_id="project", config_reference="local-index",
                                                       approval_reference="demo"))
        chains = checked(core, "tool.invoke", {"tool_id": "star_path", "approval_reference": "demo",
                         "arguments": {"start": "Fern", "predicates": ["uses", "owned_by"]}})["result"]
        result = checked(core, "retrieval.query", {"query": "spreadsheets", "purpose": "demo"})
        if not result["sources"] or chains[0][-1]["object"] != "Data team":
            raise ValueError("no cited answer")
        checked(core, "memory.write", {"scope": "decision", "purpose": "demo",
                                      "records": [{"owner": "Data team"}]})
    finally:
        core.close()
    reopened = OrchestrationCore.for_project(database, "Fern", memory_path=memory)
    try:
        recalled = checked(reopened, "memory.read", dict(scope="decision", query="Data", purpose="demo"))
        rejected = reopened.handle(envelope("tool.invoke", {"tool_id": "star_search",
                                   "approval_reference": "demo", "arguments": {"query": "Data"}}))
        if recalled["records"] != [{"owner": "Data team"}] or rejected["kind"] != "error":
            raise ValueError("restart mismatch")
    finally:
        reopened.close()
    register("detach", *args, apply=True)
    if config.read_bytes() != original or not attach["changed"]:
        raise ValueError("settings restoration failed")
    return {"tools": connection["capabilities"], "ownership": [r["id"] for r in chains[0]],
            "search_hits": len(result["sources"]), "memory_after_restart": True,
            "unconnected_call_refused": True, "restored": True, "live_host_verified": False}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(run(Path(td).resolve()), indent=2))
