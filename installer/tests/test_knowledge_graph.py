"""Knowledge Graph contract tests with disposable records and no remote access."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts

SCRIPT = "modules/knowledge-graph/graph.py"
spec = importlib.util.spec_from_file_location("knowledge", ROOT / SCRIPT)
kg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kg)
QUESTION = "Who owns the service behind order exports?"


def response():
    doc = dict(id="R1", project="Fern", kind="document", source="Operations guide, page 5",
               text="Order exports run in Fern.", entity="Fern", state="active")
    return dict(status="ok", project="Fern", question=QUESTION, records=[doc])


@pytest.fixture
def args():
    return dict(schema=kg.read_json(kg.HERE / "ontology.json"),
                data=kg.read_json(kg.MARM / "example.json"), project="Fern",
                predicates=["uses", "owned_by"], question=QUESTION, topic="order exports")


def test_citations_and_gap(args):
    calls = []

    def reader(project, question):
        calls.append((project, question))
        return response()

    args["rag"] = reader
    result = kg.answer(**args)
    assert calls == [("Fern", QUESTION)]
    assert result["answer"]["name"] == "Data Operations"
    assert result["answer"]["source"] == "Team directory T-04"
    assert result["passages"][0]["source"] == "Operations guide, page 5"
    assert [s["records"][0]["id"] for s in result["steps"]] == ["G1", "G2"]
    assert result["steps"][1]["records"][0]["original_object"] == "Data team"
    assert result["steps"][1]["rule"] == "Ownership rule R2"
    args["data"]["records"].pop()
    gap = kg.answer(**args)
    assert gap["answer"] is None and gap["status"] == "missing_link"
    assert gap["gap"]["predicate"] == "owned_by" and len(gap["steps"]) == 1
    assert gap["gap"]["entity"]["id"] == "S-03"


def test_reload_selected_documents(tmp_path, args):
    doc = tmp_path / "handbook.md"
    doc.write_text("Order exports run in Fern.")
    args["library"] = kg.connector.Library(tmp_path, "Fern", [doc.name])
    good = kg.answer(**args)
    assert good["answer"]["id"] == "T-04"
    assert good["passages"][0]["source"] == "handbook.md line 1"
    doc.write_text("Register a new user.")
    assert kg.answer(**args)["status"] == "missing_document"
    doc.write_text("@link Fern | uses | Import service")
    with pytest.raises(ValueError):
        kg.answer(**args)
    doc.unlink()
    with pytest.raises(OSError):
        kg.answer(**args)


@pytest.mark.parametrize("bad", ["schema", "data", "record", "rag", "question",
                                "entity", "alias", "type", "rule", "injected", "duplicate"])
def test_refuse_inconsistent_evidence(args, bad):
    result = response()
    args["rag"] = lambda *_: result
    records = args["data"]["records"]
    if bad in ("schema", "data"):
        args[bad]["project"] = "Other"
    elif bad == "record":
        records[-1]["project"] = "Other"
    elif bad == "rag":
        result["project"] = "Other"
    elif bad == "question":
        result["question"] = "Wrong question"
    elif bad == "entity":
        result["records"][0]["entity"] = "unknown"
    elif bad == "alias":
        args["schema"]["entities"][-1]["aliases"].append("FERN")
    elif bad == "type":
        records[-1]["object"] = "Fern"
    elif bad == "rule":
        args["predicates"] = ["owned_by", "uses"]
    elif bad == "injected":
        result["records"] = [records[-1]]
    elif bad == "duplicate":
        result["records"][0]["id"] = "g1"
    with pytest.raises(ValueError):
        kg.answer(**args)


def test_coverage_and_timeouts(args):
    args["library"] = kg.connector.Library(kg.HERE, "Fern", ["handbook.md"])
    report = dict(response(), status="partial", missing_sources=["Register"])
    partial = kg.answer(**args, rag=lambda *_: report)
    assert partial["missing_sources"] == ["Register"] and partial["answer"] is None
    assert {p["origin"] for p in partial["passages"]} == {"rag", "local"}

    def timeout(*_):
        raise TimeoutError

    fail = kg.answer(**args, rag=timeout)
    assert fail["status"] == "partial" and fail["answer"] is None
    assert fail["passages"][0]["origin"] == "local"
    assert kg.answer(**args)["status"] == "ok"


def test_conflicts_inactivity_and_cycles(args):
    records = args["data"]["records"]
    records.append(response()["records"][0])
    added = dict(id="T-05", type="team", name="Finance", source="Team directory")
    args["schema"]["entities"].append(added)
    records.append(dict(records[-2], id="G3", object="T-05"))
    conflict = kg.answer(**args)
    assert conflict["status"] == "ambiguous" and conflict["answer"] is None
    records[-1]["state"] = "retired"
    assert kg.answer(**args)["answer"]["id"] == "T-04"
    records[-3]["state"] = "retired"
    assert kg.answer(**args)["status"] == "missing_link"
    args["schema"]["relations"].append({"predicate": "feeds", "from": "service",
                                        "to": "project", "source": "Rule 3"})
    args["predicates"] = ["uses", "feeds"]
    records.append(dict(records[-1], id="G4", predicate="feeds", object="Fern", state="active"))
    assert kg.answer(**args)["status"] == "cycle"


def test_ambiguous_documents(args):
    args["schema"]["entities"].append(dict(id="P2", type="project", name="River", source="Book"))
    doc = response()["records"][0]
    args["data"]["records"].extend([doc, dict(doc, id="R2", entity="P2")])
    assert kg.answer(**args)["status"] == "ambiguous"


@pytest.mark.parametrize("mode", ["watch", "off"])
def test_no_io_when_inactive(mode):
    def unexpected(*args):
        pytest.fail("disabled retrieval")
    assert kg.answer(None, None, None, None, [], rag=unexpected, mode=mode)["status"] == mode


def test_extracted_pack(tmp_path):
    cat = parts.catalog()
    selected = parts.select(cat, ["knowledge-graph", "marm"])
    assert [p["id"] for p in selected] == ["marm", "knowledge-graph"]
    bundle = tmp_path / "graph.zip"
    bundle.write_bytes(parts.archive(parts.assemble(ROOT, cat, selected)))
    with zipfile.ZipFile(bundle) as archive:
        archive.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts"
    assert "knowledge-graph [auto]" in (folder / "STARLOTUS.md").read_text(encoding="utf-8")
    cmd = [sys.executable, "-I", "-B", str(folder / SCRIPT)]
    subprocess.run(cmd + ["--self-test"], check=True, cwd=folder)
    answer = subprocess.check_output(cmd + ["--demo", "complete"], cwd=folder)
    assert json.loads(answer)["answer"]["id"] == "T-04"
    missing = subprocess.run(cmd + ["--demo", "missing"], cwd=folder, capture_output=True)
    assert missing.returncode == 1 and json.loads(missing.stdout)["answer"] is None
    for mode in ("off", "watch"):
        raw = subprocess.check_output(cmd + ["--mode", mode, "--file", "absent.md"], cwd=folder)
        assert json.loads(raw)["status"] == mode
