"""Opt-in tool calls through real runtimes, using temporary profiles and no model prompt.

Set STARLOTUS_TEST_CODEX to a trusted Codex executable. For Pi, set
STARLOTUS_TEST_PI to the installed SDK's dist/index.js and STARLOTUS_TEST_NODE
to the Node executable. Use absolute paths. The hosts run with your OS permissions.
Run [PowerShell or bash] python -B -m pytest -q installer/tests/test_local_integrations.py
"""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib.demo_cases import environment
from installer.lib.native import register
from installer.lib.native_demo import build


def installed(name):
    key = "STARLOTUS_TEST_" + name
    if not os.environ.get(key):
        pytest.skip(f"Supply {key} for this runtime check")
    path = Path(os.environ[key])
    assert path.is_absolute() and path.is_file()
    return path.resolve()


@contextmanager
def project(root, host):
    home, state, cwd = (root.resolve() / name for name in ("home", "state", "project"))
    for folder in (home, state, cwd):
        folder.mkdir(mode=0o700)
    env = environment(home)
    env.pop("PYTHONPATH", None)
    env.update(CODEX_HOME=str(home), PI_CODING_AGENT_DIR=str(home / "pi"), PI_OFFLINE="1",
               HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1")
    source, db = ROOT / "modules/marm/example.json", state / "fern.db"
    config = home / "config.toml" if host == "codex" else cwd / "starlotus.ts"
    build(db, "Fern", [source])
    register("attach", host, config, state, db, "Fern", apply=True)
    try:
        yield cwd, env, hashlib.sha256(source.read_bytes()).hexdigest()
    finally:
        register("detach", host, config, state, apply=True)
        assert not config.exists()


def call_codex(proc, cwd):
    messages = queue.Queue()

    def read():
        for line in proc.stdout:
            messages.put(json.loads(line))
        messages.put(None)

    threading.Thread(target=read, daemon=True).start()

    def rpc(key, method, **params):
        request = dict(method=method, params=params)
        if key is not None:
            request["id"] = key
        proc.stdin.write(json.dumps(request).encode() + b"\n")
        proc.stdin.flush()
        deadline = time.monotonic() + 40
        while key is not None:
            response = messages.get(timeout=max(0, deadline - time.monotonic()))
            assert response is not None
            if response.get("id") == key:
                assert "error" not in response
                return response["result"]

    rpc(1, "initialize", clientInfo=dict(name="project_check", version="0.1"),
        capabilities=dict(experimentalApi=True))
    rpc(None, "initialized")
    start = rpc(2, "thread/start", ephemeral=True, cwd=str(cwd), sandbox="read-only")
    hit = rpc(3, "mcpServer/tool/call", threadId=start["thread"]["id"], server="starlotus",
              tool="star_search", arguments={"query": "spreadsheets"})
    assert not hit.get("isError")
    return json.loads(hit["content"][0]["text"])


def test_codex_app_server(tmp_path):
    codex = installed("CODEX")
    with project(tmp_path, "codex") as (cwd, env, digest):
        with subprocess.Popen([codex, "app-server"], cwd=cwd, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
            try:
                result, = call_codex(proc, cwd)
                assert result["id"] == "D-17" and result["sha256"] == digest
            finally:
                proc.stdin.close()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def test_pi_session(tmp_path):
    module, node = installed("PI"), installed("NODE")
    script = """
    const {createAgentSession, DefaultResourceLoader, SessionManager, getAgentDir} =
        await import(process.argv[1]);
    const resourceLoader = new DefaultResourceLoader({
        cwd:process.cwd(), agentDir:getAgentDir(), additionalExtensionPaths:['./starlotus.ts']
    });
    await resourceLoader.reload();
    const {session} = await createAgentSession({resourceLoader, sessionManager:SessionManager.inMemory()});
    try {
        await session.bindExtensions({});
        const search = session.agent.state.tools.find(t => t.name === 'star_search');
        const hit = await search.execute('test', {query:'spreadsheets'});
        console.log(JSON.stringify(hit.details));
    } finally {
        session.dispose();
    }
    """
    with project(tmp_path, "pi") as (cwd, env, digest):
        output = subprocess.check_output([node, "--input-type=module", "-e", script, module.as_uri()],
                                         cwd=cwd, env=env, timeout=60)
        result, = json.loads(output.splitlines()[-1])
        assert result["id"] == "D-17" and result["sha256"] == digest
