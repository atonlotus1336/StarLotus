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
    assert home.index("## Install StarLotus") < home.index("(docs/parts/README.md)")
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


def test_home_links_to_one_complete_catalogue():
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    index = (ROOT / "docs/parts/README.md").read_text(encoding="utf-8")
    assert "(docs/parts/README.md)" in home and "**How to read delivery labels**" in index
    headings = [
        "Foundation", "Context management", "Memory and knowledge",
        "Cognitive enhancement", "Safety and governance", "Agent orchestration",
        "Performance and scaling", "Infrastructure and automation",
        "Adaptive communication", "Harness interoperability",
    ]
    assert re.findall(r"^## (.+)$", index, re.M) == ["How to choose", *headings]
    names = []
    for position, heading in enumerate(headings, 1):
        slug = heading.lower().replace(" ", "-")
        legacy = "shared" if position == len(headings) else f"{position:02d}"
        assert f"](#{slug})" in index.split("How to choose", 1)[0]
        assert f'<a name="{legacy}--{slug}"></a>' in index
        section = index.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"^\| \[([^\]]+)\]\(", section, re.M)
        assert rows
        names.extend(rows)
        if heading == "Adaptive communication":
            assert "### Adaptive Communication Layer components" in section
            bundle = next(row for row in parts.catalog()["parts"] if row["id"] == "adaptive-communication")
            cards = {row["id"]: row["name"] for row in parts.catalog()["parts"]}
            assert rows == ["Adaptive Communication Layer", "Learning Hooks",
                            *(cards[key] for key in bundle["pack_requires"])]
    assert sorted(names) == sorted(row["name"] for row in parts.catalog()["parts"])


def test_home_module_groups_match_the_catalogue():
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    catalogue = home.split("## Module catalogue\n", 1)[1].split("\n## ", 1)[0]
    sections = re.findall(r"<details>(.*?)</details>", catalogue, re.S)
    index = (ROOT / "docs/parts/README.md").read_text(encoding="utf-8")
    groups = re.split(r"^## ", index, flags=re.M)[2:]  # Skip the intro and selection guide.
    for section, group in zip(sections, groups, strict=True):
        heading, _, table = group.partition("\n")
        assert heading in section.split("</summary>", 1)[0]
        rows = re.findall(r"^\| \[([^]]+)\]\(([^)]+)\) \| [^|]+ \| ([^|]+) \|", table, re.M)
        assert rows and section.count("<picture>") == 1
        assert any(f'src="docs/parts/figures/{path.split("/")[0]}.webp"' in section
                   for _, path, _ in rows)
        for name, path, delivery in rows:
            label = f"[{name}](docs/parts/{path}#understand)"
            assert catalogue.count(label) == 1
            entry, = [line for line in section.splitlines() if label in line]
            assert entry.split("|")[2].strip() and entry.endswith(f"| {delivery} |")


def test_two_setups_and_five_levels_preserve_historical_recipes():
    home = (ROOT / "README.md").read_text(encoding="utf-8")
    guide = (ROOT / "docs/UNIVERSAL-INSTALL.md").read_text(encoding="utf-8")
    levels = (ROOT / "docs/LOCAL-MODELS.md").read_text(encoding="utf-8")
    for page in (home, guide):
        assert re.findall(r"^\| \[\*\*([^*]+)\*\*\]", page, re.M) == ["Essentials", "Advanced"]
    assert guide.count("## Apply and verify\n") == 1
    assert guide.index("#### Full\n") < guide.index(" --all\n")
    assert guide.index("## Advanced profiles") > guide.index("## Apply and verify")
    for number, title in enumerate(("Focus", "Validation", "Retrieval", "Review", "Coordination"), 1):
        assert f"[{number} · {title}](docs/LOCAL-MODELS.md#level-{number})" in home
        assert f'<a name="level-{number}"></a>' in levels
        assert f"## Level {number} · {title}" in levels
    recipes = [line for line in levels.splitlines() if "--harness generic --part " in line]
    assert len(recipes) == 5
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
        command = recipes[number-1]
        assert re.findall(r"--part ([\w-]+)", command) == expected
        assert "--all" not in command and "--apply" not in command
