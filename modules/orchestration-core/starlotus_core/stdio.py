"""Short-lived MCP sessions for the host's fixed, read-only StarLotus search server."""
import json
import os
from pathlib import Path
from queue import Queue
import subprocess
import sys
from threading import Thread

from .errors import CoreError


class ProjectTools:
    names = ("star_status", "star_search", "star_path")

    def __init__(self, database, project, reference="local-index"):
        self.reference = reference
        self.project = project
        script = Path(__file__).resolve().parents[2] / "adapters/native_server.py"
        self.command = (sys.executable, "-I", "-B", str(script), "--database",
                        str(Path(database).resolve(strict=True)), "--project", project)

    def discover(self):
        return self._session(None, {})

    def call(self, name, arguments):
        if name not in self.names or not isinstance(arguments, dict):
            raise CoreError("TOOL_REFUSED", "Unknown project tool or invalid arguments.")
        return self._session(name, arguments)

    def _session(self, name, arguments):
        env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}
        try:
            with subprocess.Popen(self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, env=env) as process:
                messages = Queue()
                def read():
                    for _ in range(3):
                        data = process.stdout.readline(1024 * 1024 + 1)
                        messages.put(data)
                        if not data:
                            break

                reader = Thread(target=read, daemon=True)
                reader.start()
                def send(method, params, key=None):
                    request = {"jsonrpc": "2.0", "method": method, "params": params}
                    if key is not None:
                        request["id"] = key
                    frame = json.dumps(request, allow_nan=False).encode() + b"\n"
                    if len(frame) > 65536:
                        raise ValueError
                    process.stdin.write(frame)
                    process.stdin.flush()
                    if key is None:
                        return
                    data = messages.get(timeout=15)
                    if len(data) > 1024 * 1024 or not data.endswith(b"\n"):
                        raise ValueError
                    reply = json.loads(data)
                    if (reply["jsonrpc"] != "2.0" or reply["id"] != key
                            or "error" in reply or reply["result"].get("isError")):
                        raise ValueError
                    return reply["result"]
                try:
                    hello = send("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "starlotus-core", "version": "1.0"}}, 1)
                    if (hello["protocolVersion"] != "2025-06-18" or "tools" not in hello["capabilities"]
                            or hello["serverInfo"]["name"] != "starlotus-knowledge"):
                        raise ValueError
                    send("notifications/initialized", {})
                    listed = [item["name"] for item in send("tools/list", {}, 2)["tools"]]
                    if sorted(listed) != sorted(self.names):
                        raise ValueError
                    result = send("tools/call", {"name": name or "star_status", "arguments": arguments}, 3)
                    value = json.loads(result["content"][0]["text"])
                    if not name and (value["project"] != self.project or value["read_only"] is not True):
                        raise ValueError
                    process.stdin.close()
                    if process.wait(timeout=10) != 0:
                        raise ValueError
                    return value if name else listed
                finally:
                    if process.poll() is None:
                        process.kill()
                        process.wait()
                    reader.join(timeout=2)
        except Exception:
            raise CoreError("MCP_REQUEST_FAILED", "Project tool did not return a valid result.") from None
