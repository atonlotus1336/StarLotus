"""Check public catalogue claims and local navigation. Reads local files only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    "README.md", "CHANGELOG.md", "KIT-MAINTENANCE.md", "THIRD-PARTY-NOTICES.md",
    "installer/README.md", "modules/prime-omp/README.md", "modules/guards/README.md",
    "docs/PRIVATE-SYSTEM-SNAPSHOT.md", "docs/PRIME-OMP-CLIENT-SETUP.md",
    "docs/LOCAL-MODELS.md", "docs/UNIVERSAL-INSTALL.md", "docs/CRITIQUE-REVIEW.md",
    "docs/parts/README.md", "docs/parts/guards/README.md", "docs/EVIDENCE.md",
    "docs/LEVEL-TRIALS.md",
)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def anchors(text):
    names = set(re.findall(r'<a\s+(?:name|id)="([^"]+)"', text))
    for title in re.findall(r"^#+\s+(.+)$", text, re.M):
        title = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", title)
        names.add(re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-"))
    return names


def links(page, text):
    clean = re.sub(r"^"+chr(96)*3+r".*?^"+chr(96)*3, "", text, flags=re.M | re.S)
    for raw in re.findall(r'\]\(([^)\s]+)\)|(?:href|src|srcset)="([^"]+)"', clean):
        link = urlsplit(raw[0] or raw[1])
        if link.scheme or link.netloc:
            continue
        path = ROOT / page
        if link.path:
            path = (path.parent / unquote(link.path)).resolve()
        if not path.is_relative_to(ROOT) or not path.exists():
            yield f"{page}: missing {link.path}"
        elif link.fragment and path.suffix == ".md" and unquote(link.fragment) not in anchors(read(path)):
            yield f"{page}: missing anchor {link.path}#{link.fragment}"


def check(pages, data, about=None):
    parts = data["parts"]
    n = len(parts)
    packs = sum(bool(p["pack_files"]) for p in parts)
    expected = (f"StarLotus provides project guidance, cited local search and edit checks "
                f"for coding assistants. {n} parts, {packs} selectable packs and "
                f"{len(data['profiles'])} installation profiles.")
    errors = []
    if about is not None and about.strip() != expected:
        errors.append("GitHub About differs from catalogue")
    for page, text in pages.items():
        errors.extend(links(page, text))
        if "system-snapshot/" in text or "restore-private-system-snapshot.py" in text:
            errors.append(f"{page}: private restore path")
        if page in ("README.md", "docs/parts/README.md"):
            if (f"**{n} parts**" not in text or f"{packs} selections" not in text
                    or any(int(x) != packs for x in re.findall(r"\b[Aa]ll (\d+) packs", text))):
                errors.append(f"{page}: stale count")
        if page == "README.md" and ("(docs/parts/README.md)" not in text or
                                   not all(f"[**{mode}**]" in text for mode in ("Essentials", "Advanced"))):
            errors.append("README needs both modes and the catalogue link")
        if page == "docs/parts/README.md":
            for part in parts:
                if sum(line.startswith("| [" + part["name"] + "](") for line in text.splitlines()) != 1:
                    errors.append(f"{page}: missing or duplicate {part['id']}")
        if page in ("README.md", "docs/LOCAL-MODELS.md", "docs/UNIVERSAL-INSTALL.md"):
            if "Choose by task" not in text or re.search(r"\b(?:Over|Up to) \d+B\b", text):
                errors.append(f"{page}: unsupported model tier")
    for name, digest in data["sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            errors.append(f"pack checksum mismatch: {name}")
    return expected, errors


def selftest(pages, data):
    for key, modified, reason in (
        ("README.md", pages["README.md"].replace(" parts**", " components**"), "stale count"),
        ("README.md", pages["README.md"].replace("[**Advanced**]", "advanced"), "both modes"),
        ("docs/parts/README.md", pages["docs/parts/README.md"].replace("| [", "| "), "missing or duplicate"),
        ("README.md", pages["README.md"] + "\n[broken](absent-example.md)", "missing absent"),
        ("README.md", pages["README.md"] + "\n[broken](#absent-example)", "missing anchor"),
        ("THIRD-PARTY-NOTICES.md", "system-snapshot/absent", "private restore"),
        ("docs/LOCAL-MODELS.md", "Choose by task\nOver 32B", "unsupported model tier"),
    ):
        _, failures = check({**pages, key: modified}, data)
        if not any(reason in item for item in failures):
            raise AssertionError(reason)
    if "GitHub About differs from catalogue" not in check(pages, data, "old counts")[1]:
        raise AssertionError("stale About")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--about", help="Exact GitHub description to check, copied separately")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    pages = {page: read(page) for page in PAGES}
    data = json.loads(read("docs/parts/parts.json"))
    expected, errors = check(pages, data, args.about)
    current = json.loads(read("installer/coverage/source-hashes.json"))
    component = json.loads(read("modules/worker-transport/PROVENANCE.json"))["component_sha256"]
    for name in ("README.md", "CHANGELOG.md", "THIRD-PARTY-NOTICES.md"):
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if current.get(name) != actual:
            errors.append(f"lifecycle digest mismatch: {name}")
        if name == "THIRD-PARTY-NOTICES.md" and component.get(name) != actual:
            errors.append("worker component notice digest mismatch")
    if errors:
        raise SystemExit("\n".join(errors))
    if args.selftest:
        selftest(pages, data)
    print(expected)
