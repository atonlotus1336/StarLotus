"""Refresh a project index from explicitly selected Markdown and text files."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marm import retrieve, validate


def source(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
            getattr(info, "st_file_attributes", 0) & 1024):
        raise ValueError("Select regular unlinked files")
    with path.open("rb") as f:
        data = f.read(131073)
    if len(data) > 131072 or b"\0" in data:
        raise ValueError("Use UTF-8 files up to 128 KiB")
    return data


class Library:
    """Scope cache to one trusted root and one project. Never persist excerpts."""
    def __init__(self, folder, project, files):
        self.folder = folder.resolve(strict=True)
        self.project = project
        self.files = tuple(files)
        if not (project.strip() and 1 <= len(files) <= 24 and
                len(set(x.casefold() for x in files)) == len(files)):
            raise ValueError("Choose one project and 1 to 24 distinct documents")
        for name in files:
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9 _.()-]{0,95}\.(md|txt)", name):
                raise ValueError("Use plain Markdown or text filenames")
        self.cache = {}

    def parse(self, name, blob):
        rows = []
        for i, raw in enumerate(blob.decode("utf-8-sig").splitlines(), 1):
            text = raw.strip()
            if not text:
                continue
            if len(text) > 4096:
                raise ValueError("Split long lines before indexing")
            row = dict(id=f"{name}:{i}", source=f"{name} line {i}", text=text,
                       kind="document", state="active", project=self.project)
            if text.startswith("@link "):
                fields = [x.strip() for x in text[6:].split("|")]
                if len(fields) != 3 or not all(fields):
                    raise ValueError("Expected @link subject | predicate | object")
                row.update(kind="link", subject=fields[0], predicate=fields[1], object=fields[2])
            rows.append(row)
            if len(rows) > 2000:
                raise ValueError("Narrow the document selection")
        return rows

    def refresh(self):
        rows, current = [], {}
        for name in self.files:
            raw = source(self.folder / name)
            key = (name, hashlib.sha256(raw).hexdigest())
            current[key] = self.cache[key] if key in self.cache else self.parse(name, raw)
            rows.extend(current[key])
            if len(rows) > 2000:
                raise ValueError("Select up to 2000 nonempty lines")
        data = dict(project=self.project, records=rows)
        validate(data, self.project)
        self.cache = current
        return data

    def ask(self, question, *, start=None, predicates=(), mode="auto"):
        route = {0: "document", 1: "relationship"}.get(len(predicates), "multi-hop")
        data = None if mode in ("off", "watch") else self.refresh()
        return retrieve(data, self.project, question, route=route, start=start,
                        predicates=predicates, mode=mode)


def self_test():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as path:
        doc = Path(path) / "team.md"
        doc.write_text("@link Fern | uses | Import\n@link Import | owner | Data\n")
        lib = Library(doc.parent, "example", [doc.name])
        assert lib.ask("owner", start="Fern", predicates=["uses", "owner"])["status"] == "ok"
        doc.write_text("New decisions")
        assert lib.ask("owner", start="Fern", predicates=["uses", "owner"])["status"] == "unavailable"
        assert lib.ask("decisions")["evidence"][0]["source"] == "team.md line 1"
        print("PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path)
    parser.add_argument("question", nargs="?")
    parser.add_argument("--file", action="append", default=[])
    parser.add_argument("--project")
    parser.add_argument("--start")
    parser.add_argument("--predicate", action="append", default=[])
    parser.add_argument("--mode", choices=["auto", "on", "watch", "off"], default="auto")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif not (args.folder and args.question and args.project):
        parser.error("Choose folder, question, --project and --file")
    else:
        try:
            library = Library(args.folder, args.project, args.file)
            print(json.dumps(library.ask(args.question, start=args.start,
                                         predicates=args.predicate, mode=args.mode), indent=2))
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
