"""Read-only MCP stdio tools scoped to the ledger and job selected by the host."""
import argparse
import json
import sys

VERSION = "2025-06-18"
TOOLS = {
    "worker_usage": "Summarize local job attempts, grants, calls and elapsed time.",
    "worker_diagnostics": "Identify failed, timed out or unresolved work for this job.",
}
LIMIT = 65536


def error(key, code, message):
    return {"jsonrpc": "2.0", "id": key, "error": {"code": code, "message": message}}


class Server:
    name = "starlotus-worker"

    def tools(self):
        return [{"name": name, "description": description,
                 "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}}
                for name, description in TOOLS.items()]

    def invoke(self, name, arguments):
        from .usage import report
        data = report(self.database, self.job)
        if name == "worker_diagnostics":
            fields = ("failed_calls", "worker_errors", "timeouts", "unresolved_calls",
                      "unresolved_runs", "needs_review")
            data = {k: data[k] for k in fields}
        return data

    def __init__(self, database, job):
        self.database = database
        self.job = job
        self.phase = "new"

    def handle(self, message):
        if (not isinstance(message, dict) or message.get("jsonrpc") != "2.0"
                or not isinstance(message.get("method"), str)
                or "result" in message or "error" in message):
            return error(None, -32600, "Invalid request")
        method = message["method"]
        params = message.get("params", {})
        if "id" not in message:
            if (method == "notifications/initialized" and self.phase == "waiting"
                    and isinstance(params, dict)):
                self.phase = "ready"
            return None
        key = message["id"]
        if type(key) not in (int, str):
            return error(None, -32600, "Invalid request ID")
        if not isinstance(params, dict):
            return error(key, -32602, "Invalid params")
        if method == "initialize" and self.phase == "new":
            info = params.get("clientInfo")
            if (not isinstance(params.get("protocolVersion"), str)
                    or not isinstance(params.get("capabilities"), dict)
                    or not isinstance(info, dict)
                    or not all(isinstance(info.get(k), str) for k in ("name", "version"))):
                return error(key, -32602, "Invalid initialize parameters")
            self.phase = "waiting"
            result = {"protocolVersion": VERSION, "capabilities": {"tools": {}},
                      "serverInfo": {"name": self.name, "version": "1.0.0"}}
        elif method == "ping":
            result = {}
        elif self.phase != "ready":
            return error(key, -32002, "Initialize first")
        elif method == "tools/list":
            result = {"tools": self.tools()}
        elif method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments", {})
            schema = next((t["inputSchema"] for t in self.tools() if t["name"] == name), None)
            if (schema is None or not isinstance(arguments, dict)
                    or set(arguments) - set(schema["properties"])
                    or set(schema.get("required", [])) - set(arguments)
                    or set(params) - {"name", "arguments", "_meta"}):
                return error(key, -32602, "Unknown tool or invalid arguments")
            try:
                data = self.invoke(name, arguments)
                result = {"content": [{"type": "text", "text": json.dumps(data)}], "isError": False}
            except Exception:
                result = {"content": [{"type": "text", "text": "Tool request refused or unavailable"}], "isError": True}
        else:
            return error(key, -32601, "Method not found")
        return {"jsonrpc": "2.0", "id": key, "result": result}

    def serve(self, stream, output):
        while line := stream.readline(LIMIT + 1):
            try:
                if len(line) > LIMIT:
                    while line and not line.endswith(b"\n"):
                        line = stream.readline(LIMIT + 1)
                    raise ValueError("oversized message")
                reply = self.handle(json.loads(line.decode("utf-8"), parse_constant=reject_constant))
            except (ValueError, RecursionError):
                reply = error(None, -32700, "Parse error")
            if reply is not None:
                output.write(json.dumps(reply, allow_nan=False).encode() + b"\n")
                output.flush()


def reject_constant(_):
    raise ValueError("invalid JSON number")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("job")
    args = parser.parse_args()
    Server(args.database, args.job).serve(sys.stdin.buffer, sys.stdout.buffer)
