"""Qualify explanations and the four independent tools from exported bytes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts
from starlotus_adapter.packs import PackControls

TOOLS = {"execution-efficiency": "efficiency", "verified-execution": "verify",
         "change-preview": "preview", "project-review": "review"}


def test_understand_precedes_examples():
    catalog = parts.catalog()
    index = (ROOT / "docs/parts/README.md").read_text(encoding="utf-8")
    assert set(catalog["profiles"]["performance"]) == set(TOOLS)
    definitions, benefits = set(), set()
    for row in catalog["parts"]:
        assert parts.guide_links(row["card"].removeprefix("docs/parts/")) in index
        card = (ROOT / row["card"]).read_text(encoding="utf-8")
        content = card.split('<a name="understand"></a>')[1].strip().split("\n## ")[0]
        what, why = content.split("**What it is**")[1].split("**How it upgrades your harness**")
        assert what.strip() and why.strip() and what not in definitions and why not in benefits
        definitions.add(what)
        benefits.add(why)


def export(tmp_path, key):
    data = parts.catalog()
    files = parts.assemble(ROOT, data, parts.select(data, [key]))
    for name, payload in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(payload)
    return tmp_path / "modules" / key / (TOOLS[key] + ".py")


def call(script, *args):
    return subprocess.run([sys.executable, "-IB", str(script), *map(str, args)],
                          input=b"", capture_output=True, timeout=30, cwd=script.parent)


@pytest.mark.parametrize("key", TOOLS)
def test_independent_self_test_and_controls(tmp_path, key, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path / "settings.json"))
    script = export(tmp_path, key)
    result = call(script, "--self-test")
    assert result.returncode == 0 and b"PASS" in result.stdout, result.stderr
    ctrl = PackControls("generic")
    prompt = "preview and verify a draft against the budget before approval"
    assert ctrl.guidance([key], prompt)
    for mode in ["off", "watch", "on"]:
        ctrl.settings["generic"] = {key: mode}
        assert bool(ctrl.guidance([key], prompt)) == (mode == "on")


def test_budget_prioritizes_required_and_rejects_invalid_counts(tmp_path):
    script = export(tmp_path, "execution-efficiency")
    query = tmp_path / "budget.json"
    data = dict(window=15, reply=4, items=[
        dict(id="extra", required=False, tokens=9, priority=8),
        dict(id="policy", required=True, tokens=6, priority=0),
        dict(id="file", required=False, tokens=4, priority=2)])
    query.write_text(json.dumps(data))
    assert json.loads(call(script, query).stdout) == {
        "include": ["policy", "file"], "defer": ["extra"], "remaining": 1, "reply": 4}
    for bad in (False, -1, 16):
        query.write_text(json.dumps(dict(data, reply=bad)))
        assert call(script, query).returncode != 0


@pytest.mark.parametrize("key", ["verified-execution", "change-preview", "project-review"])
def test_scope_staleness_and_no_piped_approval(tmp_path, key):
    script = export(tmp_path, key)
    note = tmp_path / "note.txt"
    original = b"Status: draft\n"
    note.write_bytes(original)
    draft = dict(file=note.name, before="draft", after="ready", sha256=hashlib.sha256(original).hexdigest())
    change, rules = tmp_path / "change.json", tmp_path / "rules.json"
    rules.write_text(json.dumps(dict(file=note.name, required=["ready"], forbidden=["draft"])))
    args = [tmp_path, change]
    if key != "change-preview":
        args.append(rules)
    inspect = ["inspect"] if key == "project-review" else []
    change.write_text(json.dumps(draft))
    result = call(script, *inspect, *args)
    assert result.returncode == 0 and json.loads(result.stdout)["line"] == 1
    if inspect:
        assert call(script, "apply", *args).returncode != 0
    for invalid in [dict(file="../note.txt"), dict(file="NUL"), dict(sha256="0"*64), dict(before="t")]:
        change.write_text(json.dumps(dict(draft, **invalid)))
        assert call(script, *inspect, *args).returncode != 0
    assert note.read_bytes() == original
