"""Exercise the packaged monitor against disposable loopback endpoints only."""
import asyncio
from contextlib import contextmanager
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "modules/live-operations/monitor.py"
spec = importlib.util.spec_from_file_location("live_monitor", SCRIPT)
monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor)


@contextmanager
def service(responses):
    requests = []

    class Health(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            requests.append(self.path)
            code = responses.pop(0)
            if code == "stall":
                time.sleep(0.3)
                return
            if code == "drop":
                return
            self.send_response(code)
            self.send_header("Location", "/do-not-follow")
            self.send_header("X-Private", "never-store")
            self.end_headers()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Health)
    thread = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
    thread.start()
    try:
        yield server.server_port, requests
    finally:
        server.shutdown()
        server.server_close()
        thread.join(2)


def cli(script, *args, code=0):
    p = subprocess.run([sys.executable, "-I", "-B", str(script), *map(str, args)],
                       capture_output=True, text=True, timeout=20)
    assert p.returncode == code, (p.stdout, p.stderr)
    return p.stdout


def test_standalone_reconnect_and_restart(tmp_path):
    sys.path.insert(0, str(ROOT))
    from installer import parts
    data = parts.catalog()
    files = parts.assemble(ROOT, data, parts.select(data, ["live-operations"]))
    script = tmp_path / "monitor.py"
    script.write_bytes(files["modules/live-operations/monitor.py"])
    assert "live-operations [auto]" in files["STARLOTUS.md"].decode()
    state = tmp_path / "status.json"
    with service([200, "drop", 503, 302, 204]) as (port, requests):
        args = ["watch", "--port", port, "--state", state, "--interval", 1, "--cap", 1]
        first = cli(script, *args, "--count", 3, code=1)
        down = monitor.load(state)
        assert down["status"] == "DOWN" and down["failures"] == 2
        second = cli(script, *args, "--count", 2)
        assert requests == ["/health"] * 5
    assert [json.loads(line)["event"] for line in (first + second).splitlines()] == [
        "START", "ALERT", "START", "RECOVERED"]
    assert "never-store" not in first + second + state.read_text()
    up = monitor.load(state)
    assert up["status"] == "UP" and up["failures"] == 0
    assert [e["event"] for e in up["events"]] == ["ALERT", "RECOVERED"]


def test_slow_response_and_reconnection():
    with service(["stall", 200]) as (port, requests):
        assert asyncio.run(monitor.probe(port, "/ready", 0.1)) == "timeout"
        assert asyncio.run(monitor.probe(port, "/ready", 2)) == "ok"
        assert requests == ["/ready", "/ready"]


def test_backoff_expiry_and_quiet_recovery():
    rows = list(monitor.example())
    assert [row["next_in"] for row in rows] == [5, 5, 10, 20, 5]
    state = monitor.initial(8000, "/health")
    state, event = monitor.tick(state, "timeout", 10)
    assert not event and state["status"] == "RETRYING"
    state, event = monitor.tick(state, "ok", 25)
    assert not event and not state["events"]
    for now in (24, state["expires"], state["expires"] + 900):
        assert monitor.view(state, now)["status"] == "STALE"
    assert monitor.view(state, 25)["status"] == "UP"
    for i in range(170):
        state, _ = monitor.tick(state, "timeout", 30 + i)
        assert state["delay"] <= 120
    assert len(state["events"]) == 1 and state["delay"] == 120
    for i in range(100):
        state, _ = monitor.tick(state, "ok" if i % 2 == 0 else "timeout", 210 + i, threshold=1)
    assert len(state["events"]) == monitor.HISTORY


def test_refuse_mixed_targets_lock_and_invalid_state(tmp_path):
    path = tmp_path / "local.json"
    args = ["watch", "--port", 8111, "--state", path, "--count", 1]
    state, _ = monitor.tick(monitor.initial(8222, "/health"), "ok", 20)
    monitor.save(path, state)
    assert json.loads(cli(SCRIPT, "status", "--state", path, code=1))["status"] == "STALE"
    cli(SCRIPT, *args, code=2)
    with monitor.exclusive(path):
        cli(SCRIPT, *args, "--port", 8222, code=2)
    assert monitor.load(path) == state
    path.write_text("unrelated file")
    cli(SCRIPT, *args, code=2)
    assert path.read_text() == "unrelated file"


@pytest.mark.parametrize("flag,value", [
    ("--port", "0"), ("--path", "/admin"), ("--interval", "0"), ("--cap", "2"),
    ("--timeout", "0"), ("--threshold", "-1"), ("--count", "-1"),
])
def test_bad_target_or_policy_never_writes(tmp_path, flag, value):
    state = tmp_path / "disabled.json"
    cli(SCRIPT, "watch", "--state", state, "--port", 8000, flag, value, code=2)
    assert not list(tmp_path.iterdir())


def test_status_is_read_only_with_fixed_clock(tmp_path, capsys, monkeypatch):
    path = tmp_path / "snapshot.json"
    state, _ = monitor.tick(monitor.initial(8000, "/health"), "ok", 50)
    monitor.save(path, state)
    monkeypatch.setattr(monitor.time, "time", lambda: 51)
    assert monitor.main(["status", "--state", str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "UP"
    assert monitor.load(path) == state
    monitor.save(path, dict(state, reason="timeout"))
    with pytest.raises(ValueError):
        monitor.load(path)


def test_only_selected_guidance_responds(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "modules/adapter-sdk"))
    from starlotus_adapter.packs import PackControls
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path / "settings.json"))
    controls = PackControls("generic")
    assert not controls.guidance([], "service unavailable")
    assert not controls.guidance(["live-operations"], "edit a document")
    assert "monitor.py status" in controls.guidance(["live-operations"], "connection lost")[0]
