"""Standalone retrieval, evidence, scope and project integration."""
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts, integrate

MOD = ROOT / "modules/marm"
spec = importlib.util.spec_from_file_location("standalone_marm", MOD / "marm.py")
marm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(marm)


@pytest.fixture
def data():
    return json.loads((MOD / "example.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("query,route,ids", [
    ("What is decision D-17?", "exact", ["D-17"]),
    ("Why use a format familiar to spreadsheet users?", "semantic", ["D-17"]),
    ("What does section 2 require?", "document", ["D1"]),
    ("Which service does Fern use?", "relationship", ["G1"]),
    ("Which team owns the service used by Fern?", "multi-hop", ["G1", "G2"]),
])
def test_questions(data, query, route, ids):
    result = marm.retrieve(data, "Fern", query)
    assert result["route"] == route
    rows = result["evidence"]
    if route in {"relationship", "multi-hop"}:
        rows = rows[0]
    assert [row["id"] for row in rows] == ids
    assert all(row["source"] for row in rows)


def test_missing_identifier_or_section_does_not_fall_back(data):
    assert not marm.retrieve(data, "Fern", "What is decision D-99?")["evidence"]
    assert not marm.retrieve(data, "Fern", "Read section 9 of the Import guide")["evidence"]


def test_no_fabricated_owner(data):
    args = dict(route="multi-hop", start="Fern", predicates=["uses", "owned_by"])
    for state in ("superseded", "revoked", None):
        data["records"][-1]["state"] = state
        assert marm.retrieve(data, "Fern", "owner", **args)["status"] == "no_match"
    data["records"].pop()
    assert not marm.retrieve(data, "Fern", "owner", **args)["evidence"]
    data["records"].pop()
    assert marm.retrieve(data, "Fern", "owner", **args)["status"] == "unavailable"


def test_scope_and_ranking(data):
    def rank(question, rows):
        assert [r["id"] for r in rows] == ["D-17"]
        return ["unknown", "G1", "D-17", "D-17"]
    result = marm.retrieve(data, "Fern", "format", rank=rank)
    assert [r["id"] for r in result["evidence"]] == ["D-17"]
    with pytest.raises(ValueError):
        marm.retrieve(data, "Other", "format", rank=rank)
    data["records"][0]["project"] = "Other"
    with pytest.raises(ValueError):
        marm.retrieve(data, "Fern", "format", rank=rank)


def test_no_cycles_or_unsupported_claims(data):
    data["records"][-1]["object"] = "Fern"
    assert not marm.retrieve(data, "Fern", "multi-hop Fern")["evidence"]
    assert not marm.retrieve(data, "Fern", "Which service does Unknown use?")["evidence"]
    with pytest.raises(ValueError):
        marm.retrieve(data, "Fern", "multi-hop Fern", predicates=["uses"] * 4)


def test_run_standalone_archive(tmp_path):
    catalog = parts.catalog()
    files = parts.assemble(ROOT, catalog, parts.select(catalog, ["marm"]))
    with zipfile.ZipFile(io.BytesIO(parts.archive(files))) as package:
        package.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts/modules/marm"
    for mode in ("auto", "on", "watch", "off"):
        enabled = mode in {"auto", "on"}
        result = subprocess.run([sys.executable, "-I", "-B", "marm.py",
                                 "example.json" if enabled else "missing.json",
                                 "What is decision D-17?", "--project", "Fern", "--mode", mode],
                                cwd=folder, check=True, capture_output=True, text=True)
        assert json.loads(result.stdout)["status"] == ("ok" if enabled else mode)


def test_modular_project(tmp_path, monkeypatch, capsys):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home / "settings.json"))
    project = tmp_path / "project"
    project.mkdir()
    instructions = project / "AGENTS.md"
    original = b"# Original instructions\r\n"
    instructions.write_bytes(original)

    def apply(*args):
        assert integrate.main(["--project", str(project), "--apply", "--yes", *args]) == 0
        return json.loads(capsys.readouterr().out)

    state = apply("--part", "marm", "--harness", "codex")
    assert state["selected"] == ["marm"] and not state["core"]
    assert (Path(state["pack_folder"]) / "modules/marm/marm.py").exists()
    assert b"marm [auto]" in instructions.read_bytes()
    apply("--part", "marm", "--mode", "watch")
    assert b"marm [watch]" in instructions.read_bytes()
    apply("--part", "marm", "--mode", "off")
    assert b"marm.py" not in instructions.read_bytes()
    apply("--part", "marm", "--remove")
    assert instructions.read_bytes() == original
