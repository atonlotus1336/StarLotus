"""Verify real source boundaries and evidence through the public index."""
from pathlib import Path
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/marm"))
from index import Index, build, document_chunks


def test_sections_and_offsets():
    text = "# One\r\n" + ("word " * 1010) + "\n## Two\n~~~sh\n# comment\n~~~\n"
    parts = list(document_chunks(text, ".md"))
    assert parts[-1][1] == "## Two\n~~~sh\n# comment\n~~~"
    for offset, chunk in parts:
        assert text.startswith(chunk, offset)
        assert len(chunk) <= 2000
        assert offset == 0 or text[offset - 1].isspace()
    assert "".join(text.split()) == "".join("".join(c.split()) for _, c in parts)


def test_source_definitions(tmp_path):
    source = tmp_path / "component.py"
    text = "def alpha():\n    pass\n\nasync def beta():\n    return 1"
    source.write_bytes(text.encode("utf8"))
    db = tmp_path / "component.db"
    build(db, "Component", [source])
    hit, = Index(db, "Component").search("beta")
    assert hit["offset"] == text.index("async")
    assert hit["excerpt"] == text[hit["offset"]:]
    assert hit["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()


def test_long_line_no_loss():
    text = "x" * 4011
    assert "".join(x for _, x in document_chunks(text, ".txt")) == text


def test_removal(tmp_path):
    db = tmp_path / "docs.db"
    guides = ["ARCHITECTURE", "QUICK-START", "UPDATE-AND-REMOVE"]
    build(db, "Docs", [ROOT / "docs" / (s + ".md") for s in guides])
    index = Index(db, "Docs")
    hit = index.search("how do I undo an installation")[0]
    assert hit["source"] == "UPDATE-AND-REMOVE.md"
    assert "Uninstall" in hit["excerpt"]
    raw = (ROOT / "docs" / hit["source"]).read_bytes().decode()
    assert raw.startswith(hit["excerpt"], hit.get("excerpt_offset", hit["offset"]))
    assert not index.search("nonexistent_identifier")


def test_titles_phrases_and_literal_identifiers(tmp_path):
    src = tmp_path / "notes.md"
    src.write_text("# Setup\nLookup add_user\n# Other\nSetup costs\n# Agent setup\nadd user",
                   encoding="utf8")
    db = tmp_path / "test.db"
    build(db, "Review", [src])
    index = Index(db, "Review")
    assert index.search("agent setup")[0]["excerpt"].startswith("# Agent setup")
    assert index.search("add_user")[0]["excerpt"].startswith("# Setup")


def test_migration_with_document_addition(tmp_path):
    from migrate import migrate

    original = tmp_path / "source.db"
    target = tmp_path / "target.db"
    build(original, "Fern", [ROOT / "modules/marm/example.json"])
    before = original.read_bytes()
    migrate(original, target, "Fern", [ROOT / "docs/UPDATE-AND-REMOVE.md"])
    assert original.read_bytes() == before
    index = Index(target, "Fern")
    assert index.search("undo installation")[0]["source"] == "UPDATE-AND-REMOVE.md"
    assert index.search("spreadsheets")[0]["id"] == "D-17"
