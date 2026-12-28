"""Opt-in checks through real runtimes, using temporary profiles and no paid inference.

Set STARLOTUS_TEST_CODEX to a trusted Codex executable. For Pi, set
STARLOTUS_TEST_PI to the installed SDK's dist/index.js and STARLOTUS_TEST_NODE
to the Node executable. Use absolute paths. The hosts run with your OS permissions.
Run [PowerShell or bash] python -B -m pytest -q installer/tests/test_local_integrations.py
See docs/LOCAL-INTEGRATIONS.md for the remaining runtime variables and scripted replies.
"""
from contextlib import contextmanager
import hashlib
import json
import os
import re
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
    # Resolving a POSIX venv symlink can silently switch to system Python.
    return path if name == "HERMES_PYTHON" else path.resolve()


def hermes_source(interpreter):
    configured = os.environ.get("STARLOTUS_TEST_HERMES_ROOT")
    folder = Path(configured) if configured else interpreter.parent.parent.parent
    tools = folder / "tools"
    if (folder.is_absolute() and (tools / "registry.py").is_file() and
            ((tools / "mcp_tool.py").is_file() or (tools / "mcp/transport.py").is_file())):
        return str(folder.resolve())
    if configured:
        raise ValueError("STARLOTUS_TEST_HERMES_ROOT must point to a trusted Hermes checkout")
    return ""


def test_hermes_source_path(monkeypatch, tmp_path):
    interpreter = tmp_path / "venv" / "bin" / "python"
    monkeypatch.setenv("STARLOTUS_TEST_HERMES_ROOT", "relative")
    with pytest.raises(ValueError):
        hermes_source(interpreter)
    monkeypatch.setenv("STARLOTUS_TEST_HERMES_ROOT", str(tmp_path))
    with pytest.raises(ValueError):
        hermes_source(interpreter)
    (tmp_path / "tools").mkdir()
    for name in ("mcp_tool.py", "registry.py"):
        (tmp_path / "tools" / name).touch()
    assert hermes_source(interpreter) == str(tmp_path.resolve())
    (tmp_path / "tools/mcp_tool.py").unlink()
    (tmp_path / "tools/mcp").mkdir()
    (tmp_path / "tools/mcp/transport.py").touch()
    assert hermes_source(interpreter) == str(tmp_path.resolve())
    monkeypatch.delenv("STARLOTUS_TEST_HERMES_ROOT")
    assert hermes_source(interpreter) == str(tmp_path.resolve())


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
    env["HERMES_HOME"] = str(home)
    config = {"codex": home / "config.toml", "pi": cwd / "starlotus.ts",
              "antigravity": home / ".gemini/config/mcp_config.json",
              "hermes": home / "config.yaml", "moa": home / "config.yaml"}[host]
    config.parent.mkdir(parents=True, exist_ok=True)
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


@pytest.mark.parametrize("automatic", [False, True])
def test_pi_session(tmp_path, automatic):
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
        const initial = [{role:'user',content:[{type:'text',text:'Why did Fern choose its export format?'}],
                          timestamp:Date.now()}];
        const injected = await session.extensionRunner.emitContext(initial);
        const enabled = Boolean(process.env.STARLOTUS_AUTO_CONTEXT_ROOT);
        if (JSON.stringify(injected).includes('D-17') !== enabled || initial[0].content.length !== 1)
            throw Error('unexpected context');
        for (const text of ['What is 7 // 2?', '[no-context] Why did Fern choose its export format?']) {
            const skipped = await session.extensionRunner.emitContext([{role:'user',content:text,timestamp:Date.now()}]);
            if (JSON.stringify(skipped).includes('D-17')) throw Error('unexpected attachment');
        }
        const search = session.agent.state.tools.find(t => t.name === 'star_search');
        const hit = await search.execute('test', {query:'spreadsheets'});
        console.log(JSON.stringify(hit.details));
    } finally {
        session.dispose();
    }
    """
    with project(tmp_path, "pi") as (cwd, env, digest):
        if automatic:
            env["STARLOTUS_AUTO_CONTEXT_ROOT"] = str(cwd)
        output = subprocess.check_output([node, "--input-type=module", "-e", script, module.as_uri()],
                                         cwd=cwd, env=env, timeout=60)
        result, = json.loads(output.splitlines()[-1])
        assert result["id"] == "D-17" and result["sha256"] == digest


@pytest.mark.parametrize("host", ["hermes", "moa"])
def test_hermes_registry(tmp_path, host):
    """MOA shares the Hermes tool registry. No council or model loop is exercised."""
    interpreter = installed("HERMES_PYTHON")
    script = """
import json
import sys
from pathlib import Path
source = sys.argv[1]
if source:
    sys.path.insert(0, source)
from importlib.util import find_spec
from tools.registry import registry
if find_spec("tools.mcp_tool") is not None:
    from tools import mcp_tool
    from tools.mcp_tool import _load_mcp_config
    modules = ("mcp_tool", "registry")
else:
    from tools import mcp as mcp_tool
    from tools.mcp.transport import _load_mcp_config
    modules = ("mcp", "mcp.transport", "registry")
if source:
    for name in modules:
        origin = Path(sys.modules["tools." + name].__file__).resolve()
        relative = Path(*name.split("."))
        expected = relative / "__init__.py" if name == "mcp" else relative.with_suffix(".py")
        if origin != Path(source) / "tools" / expected:
            raise RuntimeError("Hermes module outside selected checkout")

if set(_load_mcp_config()) != {"starlotus"}:
    raise RuntimeError("expected a single temporary server")
try:
    names = mcp_tool.discover_mcp_tools()
    name, = [n for n in names if n.endswith("star_search")]
    response = registry.dispatch(name, {"query": "spreadsheets"})
    if isinstance(response, str):
        response = json.loads(response)
    print("RESULT " + response["result"])
finally:
    mcp_tool.shutdown_mcp_servers()
"""
    with project(tmp_path, host) as (cwd, env, digest):
        output = subprocess.check_output(
            [interpreter, "-I", "-B", "-c", script, hermes_source(interpreter)],
            cwd=cwd, env=env, timeout=240)
        line, = [line for line in output.splitlines() if line.startswith(b"RESULT ")]
        result, = json.loads(line[7:])
        assert result["id"] == "D-17" and result["sha256"] == digest


@pytest.mark.parametrize("host,variable", [("claude-code", "CLAUDE"), ("opencode", "OPENCODE")])
def test_scripted_model_with_live_cli(host, variable):
    executable = installed(variable)
    path = ROOT / "modules/benchmarks/host_checks.py"
    output = subprocess.check_output([sys.executable, "-B", path, host, executable], timeout=120)
    result = json.loads(output)
    assert result["restored"] and result["citation"] == "D-17" and result["model"] == "scripted"


def test_antigravity_lists_managed_entry(tmp_path):
    """The CLI listing proves discovery only."""
    executable = installed("AGY")
    with project(tmp_path, "antigravity") as (cwd, env, _):
        result = subprocess.run([executable, "mcp", "list"], cwd=cwd, env=env,
                                capture_output=True, check=True, timeout=180)
        assert re.search(rb"(?m)^starlotus\s+stdio\s+enabled\s+.*native_server\.py",
                         result.stdout + result.stderr)


def test_claude_pre_tool_evidence():
    executable = installed("CLAUDE")
    path = ROOT / "modules/benchmarks/host_checks.py"
    output = subprocess.check_output([sys.executable, "-B", path, "claude-code", executable, "--automatic"],
                                     timeout=120)
    result = json.loads(output)
    assert result["before_tool"] and result["restored"]
