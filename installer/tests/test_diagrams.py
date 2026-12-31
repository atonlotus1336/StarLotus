"""Check visual navigation in the repository and every independent file pack."""
import hashlib
from pathlib import Path
import posixpath
import re
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from installer import parts


def check_diagram(name, text, read):
    pictures = re.findall(r'<picture>(.*?)</picture>', text, re.S)
    assert len(pictures) == 1, name
    picture = pictures[0]
    assert 'media="(max-width: 740px)"' in picture
    assert len(re.search(r'alt="([^"]+)"', picture)[1]) >= 50
    desktop = re.search(r'img src="([^"]+)"', picture)[1]
    mobile = re.search(r'srcset="([^"]+)"', picture)[1]
    assert mobile == desktop.replace(".webp", "-mobile.webp"), name
    assert f'href="{desktop}"' in text, name
    for size, relative in enumerate((desktop, mobile)):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), relative))
        assert target.startswith(("docs/parts/figures/", "assets/"))
        data = read(target)
        assert data[:4] == b"RIFF" and data[8:16] == b"WEBPVP8L", target
        assert int.from_bytes(data[4:8], "little") + 8 == len(data), target
        assert data[20] == 0x2F, target
        dimensions = int.from_bytes(data[21:25], "little")
        width = (dimensions & 0x3FFF) + 1
        height = ((dimensions >> 14) & 0x3FFF) + 1
        assert min(width, height) >= 500 and (width < height) == bool(size), target
    return desktop


def test_each_guide_has_a_specific_diagram():
    catalog = parts.catalog()
    visuals = set()
    for row in catalog["parts"]:
        name = row["card"]
        text = (root / name).read_text(encoding="utf-8")
        start = text.index("**How it upgrades your harness**")
        assert start < text.index("<picture>") < text.index("## Install"), name
        image = check_diagram(name, text, lambda path: (root / path).read_bytes())
        assert Path(image).stem == row["id"]
        visuals.add(hashlib.sha256((root / name).parent.joinpath(image).read_bytes()).digest())
    assert len(visuals) == len(catalog["parts"])


def test_technical_readmes_and_overviews():
    for folder in ("installer", "modules", "system", "n8n-integration", "practice-loop", "docs"):
        for path in (root / folder).rglob("README.md"):
            if ".pytest_cache" in path.relative_to(root).parts:
                continue
            if path.relative_to(root).parts[0] == "installer" and path.parent != root / "installer" and not path.is_relative_to(root / "installer/modules"):
                continue
            check_diagram(path.relative_to(root).as_posix(), path.read_text(encoding="utf-8"),
                          lambda p: (root / p).read_bytes())
    name = "docs/ARCHITECTURE.md"
    check_diagram(name, (root / name).read_text(encoding="utf-8"), lambda p: (root / p).read_bytes())


def test_home_overviews_and_module_illustrations():
    text = (root / "README.md").read_text(encoding="utf-8")
    visible = re.sub(r"<details>.*?</details>", "", text, flags=re.S)
    for stem in ("assets/starlotus-map", "assets/task-example"):
        assert f'<img src="{stem}.webp"' in visible

    blocks = re.findall(r'<a href="[^"]+">\s*<picture>.*?</picture>\s*</a>', text, re.S)
    assert len(blocks) == text.count("<picture>")
    images = {check_diagram("README.md", block, lambda p: (root / p).read_bytes())
              for block in blocks}
    assert len(images) == len(blocks)

    # The original hierarchy predates the mobile variants.
    original = "assets/harness-fusion-hierarchy.webp"
    assert f'href="{original}"' in text and f'src="{original}"' in text
    assert (root / original).read_bytes()[8:12] == b"WEBP"


def test_every_export_contains_its_own_images():
    catalog = parts.catalog()
    for row in catalog["parts"]:
        if not row["pack_files"]:
            continue
        chosen = parts.select(catalog, [row["id"]])
        files = parts.assemble(root, catalog, chosen)
        for path, data in files.items():
            if path.endswith("/README.md"):
                check_diagram(path, data.decode("utf-8"), files.__getitem__)
        keys = {item["id"] for item in chosen}
        assert {path for path in files if path.startswith("docs/parts/figures/")} == {
            f"docs/parts/figures/{key}{suffix}.webp" for key in keys for suffix in ("", "-mobile")
        }
