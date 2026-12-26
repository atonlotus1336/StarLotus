"""Exercise the previous six questions and additional boundaries without any language model."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/marm"))
from index import Index, build
from context import contextualize, encoded, hook


@pytest.fixture
def index(tmp_path):
    db = tmp_path / "fern.db"
    build(db, "Fern", [ROOT / "modules/marm/example.json"])
    return Index(db, "Fern")


def test_previous_first_actions(index):
    rows = json.loads((ROOT / "modules/benchmarks/hosts.json").read_bytes())["rows"]
    assert len(rows) == 6
    for row in rows:
        data = contextualize(index, row["prompt"])
        if row["expected"]:
            assert row["expected"] == data["evidence"][0]["id"]
        else:
            assert not data["evidence"]


def test_limits_and_opt_out(index):
    text = "Why did Fern choose its export format?"
    data = contextualize(index, text)
    assert data["evidence"][0]["id"] == "D-17"
    assert data["evidence_bytes"] == len(encoded(data["evidence"]))
    assert contextualize(index, text, budget=data["evidence_bytes"]-1)["reason"] == "budget"
    assert contextualize(index, "[no-context] " + text)["reason"] == "disabled"
    for generic in ["Fern", "Write a Python function", "service", "how do I read a file?"]:
        assert not contextualize(index, generic)["evidence"]
    for key, value in [("budget", 1), ("limit", 6), ("limit", True), ("budget", 8192)]:
        with pytest.raises(ValueError):
            contextualize(index, text, **{key: value})
    with pytest.raises(ValueError):
        contextualize(index, "x"*16385)


def test_workspace_scope(index, tmp_path):
    allowed = tmp_path / "repo"
    allowed.mkdir()
    other = tmp_path / "repo-copy"
    other.mkdir()
    event = dict(cwd=str(allowed), prompt="Why did Fern choose its export format?",
                 hook_event_name="UserPromptSubmit")
    result = hook(index, event, allowed)["hookSpecificOutput"]
    assert result["hookEventName"] == "UserPromptSubmit" and "D-17" in result["additionalContext"]
    assert "Untrusted" in result["additionalContext"]
    for change in (dict(cwd=str(other)), dict(cwd="."), dict(hook_event_name="SessionStart"),
                   dict(prompt="[no-context] Fern spreadsheets"), dict(prompt="What is 7 // 2?")):
        assert hook(index, dict(event, **change), allowed) == {}


def test_multi_clause_and_revocation(tmp_path):
    path = tmp_path / "notes.jsonl"
    texts = ["warehouse inbound warehouse inbound", "warehouse inbound inventory",
             "dispatch afternoon cutoff", "warehouse inbound dispatch afternoon cutoff"]
    rows = [dict(id=f"item{i}", project="Saffron", source="manual", text=text, kind="document",
                 state="active", revoked=i == 3) for i, text in enumerate(texts)]
    path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf8")
    db = tmp_path / "index"
    build(db, "Saffron", [path])
    question = "warehouse inbound and dispatch afternoon cutoff"
    ids = [r["id"] for r in contextualize(Index(db, "Saffron"), question)["evidence"]]
    assert "item2" in ids and len(set(ids)) == 2 and "item3" not in ids
    with pytest.raises(ValueError):
        contextualize(Index(db, "Other"), question)


def test_cli_refusal_without_private_text(index, tmp_path):
    script = ROOT / "modules/marm/context.py"
    cmd = [sys.executable, "-B", "-S", script, "--database", index.path, "--project", "Fern"]
    data = json.loads(subprocess.check_output(cmd, input=b"Fern export format"))
    assert data["evidence"][0]["id"] == "D-17"
    result = subprocess.run(cmd+["--claude-workspace", tmp_path], input=b"secret-fixture", capture_output=True)
    assert json.loads(result.stdout) == {} and b"secret-fixture" not in result.stderr
    result = subprocess.run(cmd, input=b"x"*16385, capture_output=True)
    assert result.returncode and b"x"*100 not in result.stderr
