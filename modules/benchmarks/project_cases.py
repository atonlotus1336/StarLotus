"""Four two-file defects seeded in disposable copies of pinned Python distributions."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import importlib.metadata
import json
import subprocess
import sys
import tempfile

PACKAGES = {
    "packaging": ("26.4", "7915b8d597b5c9392839b3e6e960702519c05a108c59663664cdf529df29f584"),
    "iniconfig": ("2.3.1", "9dd0aed80504ff385aae77e6d1be916f69d5721f31deb2939eb4eec93e0741de"),
}

NOTES = {
    "packaging": [
        "Source archive metadata uses a lowercase project name. Dots turn into a hyphen.",
        "A release candidate uses rc. The words preview and pre refer to release candidates.",
        "Wheel build numbers start with a digit. Build tags are separate from package versions.",
        "The beta prerelease label is abbreviated to the single lowercase letter b.",
        "Repeated project name separators collapse to one hyphen. An underscore also becomes a hyphen.",
        "Canonical version formatting strips trailing zero components in release numbers by default.",
        "A post release has the label post. A missing post release number means zero.",
        "The alpha prerelease label is abbreviated to the single lowercase letter a.",
    ],
    "iniconfig": [
        "The legacy constructor retains inline comments. It is separate from the parse class method.",
        "Multiline values retain line boundaries. Join continuation lines with one newline character.",
        "A key before the first section is invalid. Duplicate keys in a section cause an error.",
        "The parse class method removes inline comments by default unless explicitly disabled.",
        "A section may contain a colon. Both equals and colon are supported for key assignments.",
        "The parse class method preserves section whitespace by default. Stripping it requires opt in.",
        "The two comment markers are hash and semicolon, in that order. Either starts a comment.",
        "Blank lines are ignored. Input may start with a single Unicode byte order mark.",
    ],
}


@dataclass(frozen=True)
class Case:
    key: str
    package: str
    request: str
    # Relative path, exact anchor with one placeholder, original literal, seeded literal.
    first: tuple
    second: tuple
    # Public API observations made only in the test process.
    checks: tuple


def version_case(key, sep, label, abbreviation, extension):
    archive = f"Map{sep}Kit-2.5{label}3{extension}"
    return Case(key, "packaging",
                f"Repair {'dots' if sep == '.' else 'underscore separators'} in project names and "
                f"the {label} prerelease label in source archives.",
                ("utils.py", f'.replace("{sep}", SLOT)', "-", "/"),
                ("version.py", f'"{label}": SLOT,', abbreviation, "dev"),
                (("archive", archive, ["map-kit", f"2.5{abbreviation}3"]),
                 ("normalize", f"New{sep}API", "new-api"),
                 ("version", f"1.0{label}7", f"1.0{abbreviation}7"),
                 ("archive", "Widget-1.2rc1.zip", ["widget", "1.2rc1"]),
                 ("normalize", "a--b", "a-b"), ("version", "1.0rev2", "1.0.post2")))


CASES = (
    version_case("archive-alpha", ".", "alpha", "a", ".tar.gz"),
    version_case("archive-beta", "_", "beta", "b", ".zip"),
    Case("comments", "iniconfig",
         "Repair the parse class method default for inline comments and restore both comment markers.",
         ("__init__.py", "strip_inline_comments: bool = SLOT,", True, False),
         ("_parse.py", "COMMENTCHARS = SLOT", "#;", "!"),
         (("parse", "[ui]\nname = Sky # default\n", {"ui": {"name": "Sky"}}),
          ("parse", "[ui]\nname = Sky ; default\n", {"ui": {"name": "Sky"}}),
          ("parse", "# note\n; note\n[ui]\non: yes", {"ui": {"on": "yes"}}),
          ("raw", "[ui]\nvalue = a # b", {"ui": {"value": "a # b"}}),
          ("legacy", "[ui]\nvalue = a ; b", {"ui": {"value": "a ; b"}}),
          ("parse", "[a]\none=1\n[b]\ntwo=2", {"a": {"one": "1"}, "b": {"two": "2"}}))),
    Case("continuations", "iniconfig",
         "Restore the parse class method default for section whitespace and the join separator for continuation lines.",
         ("__init__.py", "strip_section_whitespace: bool = SLOT,", False, True),
         ("_parse.py", "sections_data[section][name] = SLOT.join(value)", "\n", " "),
         (("parse", "[ UI ]\nitems = one\n  two", {" UI ": {"items": "one\ntwo"}}),
          ("parse", "[ X ]\nx=y", {" X ": {"x": "y"}}),
          ("parse", "[X]\nx=y\n  z\n  w", {"X": {"x": "y\nz\nw"}}),
          ("trim", "[ UI ]\nitems = one", {"UI": {"items": "one"}}),
          ("parse", "[a]\none=1", {"a": {"one": "1"}}),
          ("parse", "[b]\ntwo: 2 # units", {"b": {"two": "2"}}))),
)


def sources(name):
    version, expected = PACKAGES[name]
    distribution = importlib.metadata.distribution(name)
    if distribution.version != version:
        raise ValueError(f"need {name}=={version}")
    root = Path(distribution.locate_file(name))
    files = {p.relative_to(root).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
             for p in root.rglob("*.py")}
    blocks = b"".join(path.encode() + b"\0" + hashlib.sha256(files[path]).digest() for path in sorted(files))
    if hashlib.sha256(blocks).hexdigest() != expected:
        raise ValueError(f"unexpected source for {name}")
    return files


# Only repository-authored Python is run. Strings from the model are always quoted as data.
PROBE = r'''
import json, sys
sys.path.insert(0, ".")
if sys.argv[1] == "packaging":
    from packaging.utils import canonicalize_name, parse_sdist_filename
    from packaging.version import Version
else:
    from iniconfig import IniConfig

def observe(kind, arg):
    if kind == "normalize":
        return canonicalize_name(arg)
    if kind == "version":
        return str(Version(arg))
    if kind == "archive":
        name, version = parse_sdist_filename(arg)
        return [name, str(version)]
    if kind == "legacy":
        return IniConfig("demo.ini", data=arg).sections
    flags = {"trim": {"strip_section_whitespace": True}, "raw": {"strip_inline_comments": False}}
    return IniConfig.parse("demo.ini", data=arg, **flags.get(kind, {})).sections

out = []
for method, arg in json.load(sys.stdin):
    try:
        out.append(observe(method, arg))
    except Exception as error:
        out.append({"exception": type(error).__name__})
print(json.dumps(out))
'''


def literal(value):
    return str(value) if isinstance(value, bool) else json.dumps(value, ensure_ascii=True)


def answer(case, value):
    if type(value) is not dict or set(value) != {"first", "second"}:
        return None
    result = []
    for field, slot in zip(("first", "second"), (case.first, case.second)):
        v = value[field]
        if type(v) != type(slot[2]) or (isinstance(v, str) and not 1 <= len(v) <= 16):
            return None
        result.append(v)
    return tuple(result)


def test_patch(case, files, values):
    """Run six functional checks in an isolated interpreter against a new package copy."""
    if answer(case, dict(zip(("first", "second"), values, strict=True))) is None:
        raise ValueError("invalid replacement")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / case.package
        for path, content in files.items():
            target = root / path
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(content)
        for slot, replacement in zip((case.first, case.second), values):
            rel, template, original, broken = slot
            path = root / rel
            source = path.read_text(encoding="utf8")
            anchor = template.replace("SLOT", literal(original))
            if source.count(anchor) != 1:
                raise ValueError("source anchor changed")
            seed = template.replace("SLOT", literal(broken))
            damaged = source.replace(anchor, seed)
            if damaged.count(seed) != 1:
                raise ValueError("ambiguous fault")
            path.write_text(damaged.replace(seed, template.replace("SLOT", literal(replacement))),
                            encoding="utf8", newline="\n")
        inputs = [(method, arg) for method, arg, _ in case.checks]
        output = subprocess.check_output([sys.executable, "-I", "-S", "-B", "-c", PROBE, case.package],
                                         cwd=folder, input=json.dumps(inputs).encode(), timeout=15)
    return [actual == expected for actual, (_, _, expected)
            in zip(json.loads(output), case.checks, strict=True)]


def validate_fixtures():
    snapshots = {name: sources(name) for name in PACKAGES}
    for case in CASES:
        slots = case.first, case.second
        for flags in ((True, True), (False, True), (True, False), (False, False)):
            values = tuple(slot[2 if good else 3] for slot, good in zip(slots, flags))
            results = test_patch(case, snapshots[case.package], values)
            if all(results) != all(flags):
                raise ValueError(f"checks fail to distinguish both edits for {case.key} {flags} {results}")
    return snapshots
