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
