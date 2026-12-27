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
    assert home.index("## Install StarLotus") < home.index("[Understand]")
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
    catalog = home.split("## Module catalogue\n", 1)[1].split("\n## ", 1)[0]
    assert not re.search(r"<details\b", home, re.I)
    assert "### How to choose" in catalog and "**How to read delivery labels**" in catalog
    headings = [
        "Foundation", "Context management", "Memory and knowledge",
        "Cognitive enhancement", "Safety and governance", "Agent orchestration",
        "Performance and scaling", "Infrastructure and automation",
        "Adaptive communication", "Harness interoperability",
    ]
    assert re.findall(r"^## (.+)$", index, re.M) == ["How to choose", *headings]
    assert re.findall(r"^### (.+)$", catalog, re.M) == ["How to choose", *headings]
    expected = []
    for position, heading in enumerate(headings, 1):
        slug = heading.lower().replace(" ", "-")
        legacy = "shared" if position == len(headings) else f"{position:02d}"
        for page in (catalog, index):
            assert f"](#{slug})" in page.split("How to choose", 1)[0]
            assert f'<a name="{legacy}--{slug}"></a>' in page
        section = index.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
        visible = catalog.split(f"### {heading}\n", 1)[1].split("\n### ", 1)[0]
        rows = [line.replace("](", "](docs/parts/") for line in section.splitlines()
                if line.startswith("| [")]
        assert rows and rows == [line for line in visible.splitlines() if line.startswith("| [")]
        if heading == "Adaptive communication":
            title = "Adaptive Communication Layer components"
            bundle = next(row for row in parts.catalog()["parts"] if row["id"] == "adaptive-communication")
            cards = {row["id"]: row["name"] for row in parts.catalog()["parts"]}
            for page, marker in ((section, f"### {title}\n"), (visible, f"#### {title}\n")):
                main, components = page.split(marker, 1)
                assert re.findall(r"^\| \[([^\]]+)\]\(", main, re.M) == [
                    "Adaptive Communication Layer", "Learning Hooks",
                ]
                assert re.findall(r"^\| \[([^\]]+)\]\(", components, re.M) == [
                    cards[part_id] for part_id in bundle["pack_requires"]
                ]
        expected.extend(rows)
    assert len(expected) == len(parts.catalog()["parts"])


def test_project_installs_share_one_guide_and_levels_keep_their_pack_counts():
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    guide = (ROOT / "docs/UNIVERSAL-INSTALL.md").read_text(encoding="utf-8")
    levels = (ROOT / "docs/LOCAL-MODELS.md").read_text(encoding="utf-8")
    assert re.findall(r"^## (.+)$", home, re.M)[:5] == [
        "Install StarLotus", "Experimental presets", "Module catalogue",
        "Configuration and removal", "Advanced documentation",
    ]
    assert home.index("| [**Essentials**]") < home.index("| [**Experimental**]")
    assert "[Essentials](LOCAL-INTEGRATIONS.md)" in guide
    for page in (home, guide):
        assert re.findall(r"^\| \[?\*\*(Experimental|Custom|Full)\*\*", page, re.M) == [
            "Experimental", "Custom", "Full",
        ]
    assert "installer/integrate.py" not in home
    assert guide.count("## Apply and verify\n") == 1
    assert guide.index("### Full\n") < guide.index(" --all\n")
    assert guide.index("## Advanced profiles") > guide.index("## Apply and verify")
    assert re.findall(r"^### (.+)$", guide, re.M) == ["Experimental", "Custom", "Full"]
    expected = []
    for number, (anchor, additions) in enumerate([
        ("3b", ["constitution", "icm", "caveman"]),
        ("8b", ["execution-efficiency", "verified-execution"]),
        ("14b", ["master-index", "marm"]),
        ("32b", ["change-preview", "project-review"]),
        ("large", ["reasoning-effort", "reasoning-shapes"]),
    ], 1):
        expected.extend(additions)
        assert f'<a name="size-{anchor}"></a>' in levels
        section = levels.split(f'<a name="level-{number}"></a>', 1)[1].split("<a name=", 1)[0]
        label = section.strip().splitlines()[0].removeprefix("## ")
        assert label.startswith(f"Level {number} ")
        for page, path in ((home, "docs/LOCAL-MODELS.md"), (levels, "")):
            assert f"[{label}]({path}#level-{number}) | {len(expected)} |" in page
        command, = [line for line in section.splitlines() if "installer/integrate.py" in line]
        assert re.findall(r"--part ([\w-]+)", command) == expected
        assert "--all" not in command and "--apply" not in command
