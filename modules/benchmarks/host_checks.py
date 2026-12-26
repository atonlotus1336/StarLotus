"""Exercise the real CLI tool path using one scripted local model reply, never a provider."""
import argparse
from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import shlex
import queue
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib.demo_cases import environment
from installer.lib.native import register
from installer.lib.native_demo import build


class ScriptedReply(BaseHTTPRequestHandler):
    """Speak a minimal Messages stream. Ask only for the named read-only fixture search."""
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path.split("?")[0] != "/v1/messages":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        if not 0 < length < 2_000_000:
            self.send_error(400)
            return
        data = json.loads(self.rfile.read(length))
        messages = json.dumps(data.get("messages", []))
        if not self.server.called and "D-17" in messages and self.server.digest in messages:
            self.server.before_tool = True
        if 'tool_result' in messages and 'D-17' in messages and self.server.digest in messages:
            self.server.received = True
        name = self.server.tool
        call = (not self.server.called and any(t["name"] == name for t in data.get("tools", [])))
        self.server.called |= call
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()

        def event(kind, **kwargs):
            frame = json.dumps(dict(type=kind, **kwargs))
            self.wfile.write(f"event: {kind}\ndata: {frame}\n\n".encode())
        event("message_start", message=dict(id="msg_fixture", type="message", role="assistant",
              content=[], model=data["model"], stop_reason=None, stop_sequence=None,
              usage=dict(input_tokens=1, output_tokens=1)))
        if call:
            block = dict(type="tool_use", id="toolu_fixture", name=name, input={})
            delta = dict(type="input_json_delta", partial_json=json.dumps(dict(query="spreadsheets")))
        else:
            block = dict(type="text", text="")
            delta = dict(type="text_delta", text="Finished.")
        event("content_block_start", index=0, content_block=block)
        event("content_block_delta", index=0, delta=delta)
        event("content_block_stop", index=0)
        event("message_delta", delta=dict(stop_reason="tool_use" if call else "end_turn",
                                         stop_sequence=None), usage=dict(output_tokens=1))
        event("message_stop")


@contextmanager
def fixture(host, digest):
    with HTTPServer(("127.0.0.1", 0), ScriptedReply) as server:
        server.tool = "mcp__starlotus__star_search" if host == "claude-code" else "starlotus_star_search"
        server.called = server.received = server.before_tool = False
        server.digest = digest
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join(timeout=5)


def claude(args, env, cwd, prompt):
    """Wait for the temporary MCP server before sending the fixture request."""
    with subprocess.Popen(args, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as process:
        inbox = queue.Queue()
        def read():
            for line in process.stdout:
                inbox.put(json.loads(line))
            inbox.put(None)

        Thread(target=read, daemon=True).start()
        deadline = time.monotonic() + 85
        def exchange(message, accept):
            process.stdin.write(json.dumps(message).encode() + b"\n")
            process.stdin.flush()
            while time.monotonic() < deadline:
                incoming = inbox.get(timeout=max(0.01, deadline-time.monotonic()))
                if incoming is None:
                    raise RuntimeError("CLI exited before completion")
                if accept(incoming):
                    return incoming
            raise TimeoutError("CLI did not become ready")
        try:
            for n in range(120):
                subtype = "initialize" if n == 0 else "mcp_status"
                reply = exchange(dict(type="control_request", request_id=str(n), request=dict(subtype=subtype)),
                                 lambda event: event.get("type") == "control_response"
                                 and event["response"]["request_id"] == str(n))
                servers = reply["response"].get("response", {}).get("mcpServers", [])
                if any(item["name"] == "starlotus" and item["status"] == "connected" for item in servers):
                    break
                time.sleep(0.25)
            else:
                raise TimeoutError("temporary server did not connect")
            result = exchange(dict(type="user", message=dict(role="user", content=prompt)),
                              lambda event: event.get("type") == "result")
            if result.get("is_error"):
                raise RuntimeError("scripted CLI turn failed")
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
    return process


@contextmanager
def workspace():
    folder = tempfile.TemporaryDirectory()
    try:
        yield folder.name
    finally:
        # On Windows a short-lived child can still hold the current directory open.
        for attempt in range(41):
            try:
                folder.cleanup()
                break
            except PermissionError:
                if attempt == 40:
                    raise
                time.sleep(0.25)


def check(host, executable, automatic=False):
    if automatic and host != "claude-code":
        raise ValueError("the temporary prompt hook applies to Claude Code")
    if not executable.is_absolute() or not executable.is_file():
        raise ValueError("select a trusted absolute executable path")
    with workspace() as raw:
        root = Path(raw).resolve()
        home, state, cwd = (root / name for name in ("home", "state", "project"))
        for folder in (home, state, cwd):
            folder.mkdir(mode=0o700)
        env = environment(home)
        env.pop("PYTHONPATH", None)
        env.update(HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1",
                   NO_PROXY="127.0.0.1", NO_COLOR="1")
        src, db = ROOT / "modules/marm/example.json", state / "fern.db"
        build(db, "Fern", [src])
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        prompt = "Why did the Fern project choose its export format?"
        config = home / "servers.json" if host == "claude-code" else cwd / "opencode.json"
        with fixture(host, digest) as server:
            url = f"http://127.0.0.1:{server.server_port}"
            if host == "claude-code":
                env.update(CLAUDE_CONFIG_DIR=str(home / "claude"), CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
                           DISABLE_AUTOUPDATER="1", ENABLE_TOOL_SEARCH="false",
                           ANTHROPIC_BASE_URL=url, ANTHROPIC_API_KEY="fixture")
                args = ["-p", "--input-format", "stream-json", "--output-format", "stream-json",
                        "--verbose", "--no-session-persistence", "--strict-mcp-config", "--mcp-config",
                        str(config), "--tools", "", "--allowedTools", server.tool]
                if automatic:
                    script = ROOT / "modules/marm/context.py"
                    command = shlex.join([Path(sys.executable).as_posix(), "-B", script.as_posix(),
                                          "--database", db.as_posix(), "--project", "Fern",
                                          "--claude-workspace", cwd.as_posix()])
                    settings = home / "hooks.json"
                    settings.write_text(json.dumps({"hooks": {"UserPromptSubmit": [{"hooks": [
                        {"type": "command", "command": command, "timeout": 10}]}]}}), encoding="utf8")
                    args += ["--settings", str(settings)]
                    if os.name == "nt" and "CLAUDE_CODE_GIT_BASH_PATH" in os.environ:
                        env["CLAUDE_CODE_GIT_BASH_PATH"] = os.environ["CLAUDE_CODE_GIT_BASH_PATH"]
            else:
                env.update(OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1",
                           OPENCODE_DISABLE_DEFAULT_PLUGINS="1", OPENCODE_DISABLE_LSP_DOWNLOAD="1")
                provider = {"npm": "@ai-sdk/anthropic", "name": "fixture",
                            "options": {"baseURL": url + "/v1", "apiKey": "fixture"},
                            "models": {"sample": {"name": "sample"}}}
                config.write_text(json.dumps({"provider": {"fixture": provider},
                    "enabled_providers": ["fixture"], "small_model": "fixture/sample",
                    "permission": {"*": "deny", server.tool: "allow"}}), encoding="utf8")
                args = ["run", "--model", "fixture/sample", prompt]
            initial = config.read_bytes() if config.exists() else None
            register("attach", host, config, state, db, "Fern", apply=True)
            try:
                if host == "claude-code":
                    result = claude([executable, *args], env, cwd, prompt)
                else:
                    result = subprocess.run([executable, *args], cwd=cwd, env=env, capture_output=True,
                                            stdin=subprocess.DEVNULL, timeout=90)
            finally:
                register("detach", host, config, state, apply=True)
            if (config.read_bytes() if config.exists() else None) != initial:
                raise ValueError("fixture rollback failed")
            if result.returncode or not server.called or not server.received:
                raise RuntimeError(f"exit {result.returncode}, requested {server.called}, cited result {server.received}")
            if automatic != server.before_tool:
                raise RuntimeError("unexpected evidence state before the first tool request")
        return {"host": host, "model": "scripted", "citation": "D-17", "sha256": digest,
                "before_tool": server.before_tool, "restored": True}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("host", choices=("claude-code", "opencode"))
    cli.add_argument("executable", type=Path)
    cli.add_argument("--automatic", action="store_true")
    args = cli.parse_args()
    print(json.dumps(check(args.host, args.executable, args.automatic)))
