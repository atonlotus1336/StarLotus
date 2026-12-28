"""Exercise the hook through stdin. No sample command is executed."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

GATE = Path(__file__).resolve().parents[2] / "modules/guards/dry-run-gate.py"


def check(payload):
    env = dict(os.environ, GUARD_POLICY=str(GATE.with_name("destructive-patterns.json")))
    reply = subprocess.run([sys.executable, "-IB", str(GATE)], check=True, timeout=15,
                           input=payload, text=True, capture_output=True, env=env)
    if reply.stdout:
        return json.loads(reply.stdout)["hookSpecificOutput"]["permissionDecision"]


@pytest.mark.parametrize("payload", ["{", "[]", "null", "{}", '{"tool_name":"Bash","tool_input":[]}',
                                     '{"tool_name":"Write","tool_input":{}}', '{"tool_name":"Bash"}'])
def test_malformed(payload):
    assert check(payload) == "ask"


@pytest.mark.parametrize("data,expected", [
    ({"argv": ["git", "status"]}, None),
    ({"argv": ["rm", "-rf", "node_modules"]}, None),
    ({"argv": ["rm", "--recursive", "--", "a b"]}, "ask"),
    ({"argv": ["rm", "-r", "scratchpad", "notes"]}, "ask"),
    ({"argv": ["rm", "-rf", "scratchpad/../notes"]}, "ask"),
    ({"argv": ["rm", "-rf", "scratchpad", "/data/example-vault/Memory"]}, "ask"),
    ({"command": ["mytool", "daemon", "run", "--replace"]}, "deny"),
    ({"command": "mytool daemon run --replace", "argv": []}, "deny"),
    ({"command": "git status", "argv": ["mytool", "daemon", "run", "--replace"]}, "deny"),
    ({"command": "rm -rf node_modules keep"}, "ask"),
    ({"command": "rm --recursive -- 'example folder'"}, "ask"),
    ({"command": "git status", "argv": ["git", "status"]}, "ask"),
    ({"command": "echo 'unfinished"}, "ask"),
    ({"argv": [None]}, "ask"),
    ({"argv": []}, "ask"),
    ({"argv": ["Remove-Item", "-recurse", "notes"]}, "ask"),
])
def test_argument_decisions(data, expected):
    assert check(json.dumps({"tool_name": "Bash", "tool_input": data})) == expected


@pytest.mark.parametrize("command,expected", [
    ("git push origin +main", "ask"),
    ("git -C demo push upstream +branch:main", "ask"),
    ("git checkout -- .", "ask"),
    ("git restore notes.md", "ask"),
    ("truncate -s 0 app.db", "ask"),
    ("R=rm; $R -rf ~/x", "ask"),
    ("echo Og== | base64 -d | sh", "ask"),
    ("pwd && truncate --size=0 data", "ask"),
    ("pwd\ngit checkout -- .", "ask"),
    ("git checkout feature", None),
    ("git push origin main", None),
    ("echo 'truncate -s 0 data'", None),
    ("echo hi >> notes.md", None),
    ("echo hi > notes.md", "ask"),
    ("printf test | wc -l", None),
    ("truncate --help", None),
    ("git checkout -- .; mytool daemon run --replace", "deny"),
])
def test_shell_segments(command, expected):
    assert check(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})) == expected
