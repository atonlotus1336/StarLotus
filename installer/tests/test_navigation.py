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
        if anchor == "understand":
            assert UNDERSTAND in available[relative].decode()
        elif anchor in {"install", "configure"}:
            assert f"## {anchor.title()}\n" in available[relative].decode()


UNDERSTAND = '<a name="understand"></a>'


def explanation(text):
    assert text.count(UNDERSTAND) == 1
    assert text.index(UNDERSTAND) < text.index("## Install") < text.index("## Configure")
    content = text.split(UNDERSTAND)[1].split("## Install")[0].strip()
    assert content.startswith("## ")
    assert content.count(chr(96) * 3) % 2 == 0
    return content


def test_each_catalog_entry_identifies_its_own_explanation():
    titles = set()
    index = (ROOT / "docs/parts/README.md").read_text(encoding="utf-8")
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    assert home.index("[Understand]") < home.index("## Install with your agent")
    for row in parts.catalog()["parts"]:
        guide = row["card"]
        text = (ROOT / guide).read_text(encoding="utf-8")
        assert text.splitlines()[0] == "# " + row["name"]
        title, _, example = explanation(text).partition("\n")
        assert title not in titles and example.strip()
        titles.add(title)
        entry, = [line for line in index.splitlines() if line.startswith(f"| [{row['name']}](")]
        assert parts.guide_links(guide.removeprefix("docs/parts/")) in entry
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
            original = (ROOT / row["card"]).read_text(encoding="utf-8")
            assert explanation(text) == explanation(original)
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


def test_home_shows_the_full_catalog_by_category():
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    index = (ROOT / "docs/parts/README.md").read_text(encoding="utf-8")
    catalog = home.split("## Choose your upgrades\n", 1)[1].split("\n## ", 1)[0]
    assert not re.search(r"<details\b", home, re.I)
    assert "### How to choose" in catalog and "**How to read delivery labels**" in catalog
    headings = re.findall(r"^## ((?:[0-9]+|Shared) · .+)$", index, re.M)
    assert [h.split(" · ")[0] for h in headings] == [
        "01", "02", "03", "04", "05", "06", "07", "08", "09", "Shared"
    ]
    assert re.findall(r"^### (.+)$", catalog, re.M) == ["How to choose", *headings]
    expected = []
    for heading in headings:
        number, name = heading.split(" · ", 1)
        slug = name.lower().replace(" ", "-")
        assert re.search(rf"\[{number} [^\]]+\]\(#{slug}\)", catalog.split("\n### ", 1)[0])
        assert f'<a name="{slug}"></a>\n\n### {heading}' in catalog
        section = index.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
        visible = catalog.split(f"### {heading}\n", 1)[1].split("\n### ", 1)[0]
        rows = [line.replace("](", "](docs/parts/") for line in section.splitlines()
                if line.startswith("| [")]
        assert rows and rows == [line for line in visible.splitlines() if line.startswith("| [")]
        expected.extend(rows)
    assert len(expected) == len(parts.catalog()["parts"])
