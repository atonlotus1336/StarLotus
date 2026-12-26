"""Shared, bounded text change contract. Treat requests strictly as data."""
import hashlib
import json
from pathlib import Path
import re
import stat

LIMIT = 256 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def read(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and
            not getattr(info, "st_file_attributes", 0) & 1024, "Use one regular, unlinked file")
    with path.open("rb") as handle:
        data = handle.read(LIMIT + 1)
    require(len(data) <= LIMIT and b"\0" not in data, "Use UTF-8 text up to 256 KiB")
    data.decode("utf-8")
    return data


def load(path):
    obj = json.loads(read(path).decode("utf-8-sig"), object_pairs_hook=unique)
    require(type(obj) is dict, "Expected an object")
    return obj


def target(root, name):
    require(type(name) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,119}", name)
            and not name.endswith(".") and not re.fullmatch(
                r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", name), "Use a single safe filename")
    return root.resolve(strict=True) / name


def preview(root, change):
    require(set(change) in ({"file", "sha256", "before", "after"}, {"file", "sha256", "content"}),
            "Check change fields")
    path = target(root, change["file"])
    original = read(path)
    require(digest(original) == change["sha256"], "Stale source. Review the current file")
    if "content" in change:
        require(type(change["content"]) is str, "Expected a complete UTF-8 draft")
        updated = change["content"].encode()
        require(0 < len(updated) <= LIMIT and b"\0" not in updated and updated != original,
                "Invalid or unchanged draft")
        report = dict(file=path.name, source=digest(original), result=digest(updated), line=1,
                      before=original.decode(), after=change["content"], mode="complete")
        return path, original, updated, report
    old, new = change["before"], change["after"]
    require(type(old) is str and old and type(new) is str and old != new, "Use distinct text")
    text = original.decode()
    pos = text.find(old)
    require(pos >= 0 and text.find(old, pos + 1) < 0, "Expected one unambiguous match")
    updated = text.replace(old, new, 1).encode()
    require(len(updated) <= LIMIT and b"\0" not in updated, "Invalid output")
    # Escape the exact text so terminal controls, whitespace and final newlines remain visible.
    report = dict(file=path.name, source=digest(original), result=digest(updated),
                  line=text.count("\n", 0, pos) + 1, before=old, after=new)
    return path, original, updated, report


def verify(change, updated, policy):
    if "content" in change:
        require(policy.get("validators"), "A complete draft needs a structured validator")
    require(set(policy) - {"validators"} == {"file", "required", "forbidden"} and
            policy["file"] == change["file"], "Policy target mismatch")
    for key in ("required", "forbidden"):
        items = policy[key]
        require(type(items) is list and all(type(x) is str and x for x in items),
                "Use arrays of nonempty literal strings")
    require(policy["required"] or policy["forbidden"] or policy.get("validators"), "Supply at least one independent check")
    if "validators" in policy:
        from validators import DEFAULT
        DEFAULT.validate(updated, policy["validators"])
    text = updated.decode()
    require(all(x in text for x in policy["required"]), "Missing required text")
    require(not any(x in text for x in policy["forbidden"]), "Forbidden text remains")


def checked(root, change, policy):
    path, original, updated, report = preview(root, change)
    verify(change, updated, policy)
    report["policy"] = digest(json.dumps(policy, sort_keys=True).encode())
    report["root"] = str(path.parent)
    report["id"] = digest(json.dumps(report, sort_keys=True).encode())
    return path, original, updated, report


def fixture(root):
    data = b"Status: draft\n"
    (root / "note.txt").write_bytes(data)
    return (dict(file="note.txt", sha256=digest(data), before="draft", after="ready"),
            dict(file="note.txt", required=["Status: ready"], forbidden=["draft"]))


def run(check):
    import argparse
    import tempfile
    parser = argparse.ArgumentParser(description="Check a single proposed text replacement without writing")
    parser.add_argument("root", type=Path, nargs="?")
    parser.add_argument("change", type=Path, nargs="?")
    if check:
        parser.add_argument("policy", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            change, policy = fixture(root)
            checked(root, change, policy) if check else preview(root, change)
            try:
                if check:
                    checked(root, dict(change, after="skipped"), policy)
                else:
                    preview(root, dict(change, sha256="0" * 64))
            except ValueError:
                print("PASS invalid draft refused" if check else "PASS stale source refused")
                return
            raise AssertionError("Invalid proposal accepted")
    if not (args.root and args.change and (not check or args.policy)):
        parser.error("Supply the project directory, change file and any required policy")
    try:
        change = load(args.change)
        result = checked(args.root, change, load(args.policy)) if check else preview(args.root, change)
        print(json.dumps(result[-1], indent=2))
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        parser.error(str(exc))
