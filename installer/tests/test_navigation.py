"""The human explanation must be reachable in a checkout and in every small archive."""
import posixpath
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts


def check_destinations(name, content, available):
    for path in re.findall(r"\]\(([^)]+)\)", content):
        if "://" in path:
            continue
        file, _, anchor = path.partition("#")
        relative = posixpath.normpath(posixpath.join(posixpath.dirname(name), file)) if file else name
        assert relative in available, (name, path)
        if anchor in {"understand", "install", "configure"}:
            assert f"## {anchor.title()}\n" in available[relative].decode()


def test_every_guide_has_a_worked_example_before_setup():
    index = (ROOT / "docs/parts/README.md").read_text(encoding="utf-8")
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    assert home.index("[Understand]") < home.index("## Install with your agent")
    for row in parts.catalog()["parts"]:
        guide = row["card"]
        text = (ROOT / guide).read_text(encoding="utf-8")
        assert text.index("## Understand") < text.index("**Expected result**") < text.index("## Install")
        assert text.index("## Install") < text.index("## Configure")
        assert parts.guide_links(guide.removeprefix("docs/parts/")) in index
        assert parts.guide_links("") in text


def test_portable_navigation():
    data = parts.catalog()
    for item in data["parts"]:
        if not item["pack_files"]:
            continue
        chosen = parts.select(data, [item["id"]])
        files = parts.assemble(ROOT, data, chosen)
        start = files["START.md"].decode()
        check_destinations("START.md", start, files)
        for row in chosen:
            assert parts.guide_links(row["card"]) in start
            text = files[row["card"]].decode()
            assert "## Try it on a small example" in text
            check_destinations(row["card"], text, files)
        for name in files:
            if name.endswith("/README.md") and not name.startswith("docs/"):
                nav = files[name].decode().splitlines()[2]
                assert "[Understand]" in nav
                check_destinations(name, nav, files)


def test_changed_guide_blocks_export():
    data = parts.catalog()
    chosen = parts.select(data, ["icm"])
    data["sha256"][chosen[0]["card"]] = "0" * 64
    with pytest.raises(ValueError, match="Guide source changed"):
        parts.assemble(ROOT, data, chosen)
