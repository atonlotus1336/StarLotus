"""Verify one read-only search offline or through a trusted headless DSH profile."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "modules/adapters"))
from native_server import KnowledgeServer
from index import Index, build

SOURCE = ROOT / "modules/marm/example.json"
QUERY = "spreadsheets"
PROMPT = (
    "Call mcp__starlotus__star_search exactly once now. "
    'Use these arguments: ARGS. '
    "Do not use any other tools. From the first hit print just its id and full "
    "sha256 separated by one space. If the tool is unavailable print BLOCKED."
)


def expected():
    return "D-17", hashlib.sha256(SOURCE.read_bytes()).hexdigest()


class TrialServer(KnowledgeServer):
    """Expose only the fixture query and return only the citation."""

    def tools(self):
        return [t for t in super().tools() if t["name"] == "star_search"]

    def invoke(self, name, arguments):
        if name != "star_search" or arguments != {"query": self.query}:
            raise ValueError("outside trial")
        first = super().invoke(name, arguments)[0]
        return [{"id": first["id"], "sha256": first["sha256"]}]

    def handle(self, message):
        response = super().handle(message)
        if isinstance(message, dict) and message.get("method") == "tools/call":
            result = (response or {}).get("result", {})
            hit = json.loads(result["content"][0]["text"])[0] if result.get("isError") is False else None
            with self.events.open("a", encoding="ascii") as log:
                log.write(json.dumps(hit) + "\n")
        return response


def offline(command, folder, query):
    messages = [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
         "clientInfo": {"name": "trial", "version": "1"}, "capabilities": {}}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list"},
        {"id": 3, "method": "tools/call", "params": {
            "name": "star_search", "arguments": {"query": query}}},
    ]
    wire = "".join(json.dumps(dict(m, jsonrpc="2.0")) + "\n" for m in messages)
    proc = subprocess.run(command, input=wire.encode(), capture_output=True, timeout=15,
                          cwd=folder, check=True)
    hello, tools, result = map(json.loads, proc.stdout.splitlines())
    if ([hello["id"], tools["id"], result["id"]] != [1, 2, 3] or
            [t["name"] for t in tools["result"]["tools"]] != ["star_search"]):
        raise ValueError("unexpected discovery")
    hit, = json.loads(result["result"]["content"][0]["text"])
    return hit["id"] + " " + hit["sha256"]


def verdict(events, answer, target):
    if not events:
        return "no_call"
    if events != [target]:
        return "unexpected_call"
    if answer.strip().split() != [target["id"], target["sha256"]]:
        return "wrong_citation"
    return "pass"


def attempt(folder, runtime, profile, search, target, prompt=PROMPT):
    folder.mkdir()
    query = search["query"]
    request = folder / "request.json"
    request.write_text(json.dumps(search), encoding="utf-8")
    command = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
               "--serve", str(request)]
    if runtime is None:
        answer = offline(command, folder, query)
    else:
        patch = folder / "trial.yml"
        server = {"id": "starlotus-trial", "name": "@deepseek-ai/dsh-mcp-client",
                  "config": {"serverName": "starlotus", "transport": "stdio",
                             "command": command[0], "args": command[1:]}}
        patch.write_text(json.dumps([{"insert": [server]}]), encoding="utf-8")
        prompt = prompt.replace("ARGS", json.dumps({"query": query}, ensure_ascii=False, separators=(",", ":")))
        proc = subprocess.run(["node", str(HERE / "launch.mjs"), str(runtime),
                               "--profile", profile, "--patch", str(patch), prompt],
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=300, cwd=folder)
        if re.search(rb"unauthorized|sign in required|not logged in|authentication required",
                     proc.stderr + proc.stdout, re.I):
            return "sign_in_required"
        if proc.returncode:
            return "launcher_error"
        answer = proc.stdout.decode("utf-8", errors="replace")
    log = folder / "events"
    events = [json.loads(line) for line in log.read_text("ascii").splitlines()] if log.exists() else []
    return verdict(events, answer, target)


def run(folder, runtime, profile, retry, search, target, execute=attempt):
    results = [execute(folder / "first", runtime, profile, search, target)]
    if retry and results == ["no_call"]:
        results.append(execute(folder / "second", runtime, profile, search, target,
                               "The previous attempt made no search. Use the tool now. " + PROMPT))
    return results


def prepare(folder, database, project, query):
    if database is None:
        database = folder / "fern.db"
        project, query = "Fern", QUERY
        build(database, project, [SOURCE])
        key, digest = expected()
    else:
        if not re.fullmatch(r"[\w -]{1,120}", query) or not query.strip():
            raise ValueError("use a short search phrase containing words, spaces or hyphens")
        hits = Index(database, project).search(query)
        if not hits:
            raise ValueError("no local match, no model request sent")
        key, digest = hits[0]["id"], hits[0]["sha256"]
        if not re.fullmatch(r"[\w.:-]{1,128}", key) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("unsupported record identifier or digest")
    return ({"database": str(database.resolve()), "project": project, "query": query},
            {"id": key, "sha256": digest})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--project")
    parser.add_argument("--query")
    parser.add_argument("--live", type=Path, metavar="RUNTIME",
                        help="trusted directory containing node_modules and the pinned DSH packages")
    parser.add_argument("--profile", help="existing headless profile without a StarLotus registration")
    parser.add_argument("--retry-miss", action="store_true",
                        help="permit one new model session only after no StarLotus call")
    args = parser.parse_args()
    if args.serve:
        search = json.loads(args.serve.read_bytes())
        server = TrialServer(search["database"], search["project"])
        server.query = search["query"]
        server.events = args.serve.with_name("events")
        server.serve(sys.stdin.buffer, sys.stdout.buffer)
        return 0
    if bool(args.live) != bool(args.profile) or (args.retry_miss and not args.live):
        parser.error("supply --live and --profile together for model requests")
    if args.profile and not re.fullmatch(r"[A-Za-z0-9_-]+", args.profile):
        parser.error("expected a profile name")
    custom = (args.database, args.project, args.query)
    if any(v is not None for v in custom) and not all(custom):
        parser.error("supply --database, --project and --query together")
    with tempfile.TemporaryDirectory() as tmp:
        runtime = args.live.resolve(strict=True) if args.live else None
        try:
            search, target = prepare(Path(tmp), *custom)
            results = run(Path(tmp), runtime, args.profile, args.retry_miss, search, target)
        except subprocess.TimeoutExpired:
            parser.exit(1, "Timed out. No further model request made.\n")
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            parser.exit(1, f"Search check failed ({type(exc).__name__}). Check the snapshot and runtime.\n")
    report = {"mode": "live" if runtime else "offline", "attempts": results}
    if results[-1] == "pass":
        report["citation"] = target
    print(json.dumps(report))
    return int(results[-1] != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
