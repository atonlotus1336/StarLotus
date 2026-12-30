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


def test_complete_passage_and_bounded_decision(tmp_path):
    from catalog import decision
    from context import contextualize, encoded

    source = ROOT / "docs/UPDATE-AND-REMOVE.md"
    db = tmp_path / "docs.db"
    build(db, "Docs", [source])
    index = Index(db, "Docs")
    query = "how do I undo an installation"
    raw = source.read_bytes()
    hit = index.search(query)[0]
    assert len(hit["excerpt"]) > 800
    assert hit["excerpt"] == raw.decode().strip()
    assert hit["sha256"] == hashlib.sha256(raw).hexdigest()
    for select in (contextualize, decision):
        result = select(index, query)
        assert result["evidence"] == [hit]
        assert result["evidence_bytes"] == len(encoded([hit])) <= 4096


def test_focus_survives_limited_space(tmp_path):
    from context import contextualize, encoded

    text = "# Notes\n" + "café " * 290 + "\norchard harvest\n" + "pear " * 70
    source = tmp_path / "fruit.md"
    source.write_bytes(text.encode())
    db = tmp_path / "fruit.db"
    build(db, "Fruit", [source])
    index = Index(db, "Fruit")
    query = "orchard harvest"
    assert index.search(query)[0]["excerpt"] == text.strip()
    result = contextualize(index, query, budget=750)
    hit, = result["evidence"]
    start = hit["excerpt_offset"]
    assert start > hit["offset"] == 0
    assert "orchard harvest" in hit["excerpt"]
    assert text.startswith(hit["excerpt"], start)
    assert text[start - 1].isspace()
    assert result["evidence_bytes"] == len(encoded([hit])) <= 750


def test_mixed_collection_keeps_record_preview(tmp_path):
    import json

    source = tmp_path / "guide.txt"
    source.write_text("apricot " * 225, encoding="utf8")
    records = tmp_path / "notes.jsonl"
    records.write_text(json.dumps(dict(id="recipe", project="Fruit", state="active",
                                      source="notes", kind="document", text="nectarine " * 200)),
                       encoding="utf8")
    db = tmp_path / "fruit.db"
    build(db, "Fruit", [source, records])
    index = Index(db, "Fruit")
    assert len(index.search("nectarine")[0]["excerpt"]) == 800
    assert len(index.search("apricot")[0]["excerpt"]) == 1799


def test_plural_heading_needs_an_exact_anchor():
    from index import passage_score

    def score(title, *words):
        return passage_score("orchard basket", title, set(words), set(), "", 0)

    assert score("notes ## Orchard baskets", "orchard", "basket") > score(
        "notes ## Orchard", "orchard", "basket")
    assert score("notes ## Baskets", "orchard", "basket") == score("notes", "orchard", "basket")
    assert score("baskets ## Orchard", "orchard", "basket") == score("notes ## Orchard", "orchard", "basket")
    assert score("notes ## Orchard add_users", "orchard", "add_user") == score(
        "notes ## Orchard", "orchard", "add_user")


def test_diverse_guides_keep_scores_and_prefixes(tmp_path):
    orchard, seasonal, weak = [tmp_path / name for name in ("orchard.md", "seasonal.md", "weak.md")]
    orchard.write_text("# Spring\npeach ripe fruit\n# Summer\npeach ripe fruit", encoding="utf8")
    seasonal.write_text("# Harvest\npeach ripe fruit and more details", encoding="utf8")
    weak.write_text("# Other\npeach", encoding="utf8")
    db = tmp_path / "guides.db"
    build(db, "Fruit", [orchard, seasonal, weak])
    index = Index(db, "Fruit")
    q = "peach fruit ripe"
    hits = index.search(q, 4)
    assert [h["source"] for h in hits] == [orchard.name, seasonal.name, orchard.name, weak.name]
    assert len({h["id"] for h in hits}) == 4
    for limit in range(1, 5):
        assert index.search(q, limit) == hits[:limit]
        assert [h["id"] for h, _ in index.ranked(q, limit)] == [h["id"] for h in hits[:limit]]
    assert [h["source"] for h in index.search("peach", 2)] == [weak.name, orchard.name]


def test_strong_repeat_beats_weak_alternative(tmp_path):
    guide, aside = tmp_path / "guide.md", tmp_path / "aside.md"
    guide.write_text("# Pear fruit\nStorage\n# Pear fruit\nPicking", encoding="utf8")
    aside.write_text("Just pear.", encoding="utf8")
    db = tmp_path / "strong.db"
    build(db, "Fruit", [guide, aside])
    assert [h["source"] for h in Index(db, "Fruit").search("pear fruit", 2)] == [guide.name] * 2
