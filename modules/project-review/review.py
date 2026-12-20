"""Interactive review of one local file. No unattended approval switch."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "change-tools"))
from contract import checked, digest, fixture, load, read, require, target


def approve(action, report):
    print(json.dumps(dict(report, action=action), indent=2))
    require(sys.stdin.isatty() and sys.stdout.isatty(), "Use an interactive terminal")
    expected = action + " " + report["id"][:12]
    return input("Type " + expected + " to confirm, or Enter to cancel\n") == expected


def save(path, data):
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    require(read(path) == data, "Backup verification failed")


def swap(path, current, replacement, backup, expected):
    info = path.lstat()
    if os.name != "nt":
        require(info.st_uid == os.getuid(), "Owner mismatch")
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".review-")
    tmp = Path(name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(replacement)
            f.flush()
            os.fsync(f.fileno())
        if os.name != "nt":
            os.chmod(tmp, stat.S_IMODE(info.st_mode) & 0o777)
        require(read(tmp) == replacement and read(backup) == expected, "Check backup")
        require(read(path) == current, "Edited during review")
        if os.name == "nt":
            import ctypes
            fn = ctypes.WinDLL("kernel32", use_last_error=True).ReplaceFileW
            fn.argtypes = [ctypes.c_wchar_p] * 3 + [ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p]
            if not fn(str(path), str(tmp), None, 0, None, None):
                raise ctypes.WinError(ctypes.get_last_error())
        else:
            os.replace(tmp, path)
        require(read(path) == replacement, "Inspect destination and backup")
    finally:
        tmp.unlink(missing_ok=True)


def apply(root, change_path, policy_path, state, *, confirm=None):
    def inspect():
        return checked(root, load(change_path), load(policy_path))
    path, original, new, report = inspect()
    if not (confirm or approve)("apply", report):
        return "Cancelled"
    require(inspect() == (path, original, new, report), "Request or inputs changed")
    folder = state / report["id"]
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    save(folder / "original", original)
    # Store only the binding and hashes beside the private backup.
    meta = {k: report[k] for k in ("root", "file", "source", "result", "id")}
    save(folder / "receipt.json", json.dumps(meta).encode())
    swap(path, original, new, folder / "original", original)
    save(folder / "applied", b"verified")
    return "Applied " + report["id"]


def undo(root, key, state, *, confirm=None):
    require(re.fullmatch("[0-9a-f]{64}", key), "Use the full review ID")
    folder = state / key
    receipt = load(folder / "receipt.json")
    require(receipt["id"] == key and str(root.resolve(strict=True)) == receipt["root"] and
            read(folder / "applied") == b"verified" and not (folder / "undone").exists(),
            "Check project, receipt and previous decisions")
    path = target(root, receipt["file"])
    old, current = read(folder / "original"), read(path)
    require(digest(current) == receipt["result"] and digest(old) == receipt["source"],
            "Current file or backup changed")
    if not (confirm or approve)("undo", dict(receipt, current=current.decode(), restore=old.decode())):
        return "Cancelled"
    save(folder / "before-undo", current)
    swap(path, current, old, folder / "original", old)
    save(folder / "undone", b"verified")
    return "Restored " + key


def self_test():
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        change, policy = fixture(root)
        request, rules = root / "change.json", root / "rules.json"
        request.write_text(json.dumps(change))
        rules.write_text(json.dumps(policy))
        state = root / "history"
        note = root / "note.txt"
        original = read(note)
        with patch.object(sys.modules[__name__], "approve", return_value=False):
            assert apply(root, request, rules, state) == "Cancelled"
            assert read(note) == original and not state.exists()
        with patch.object(sys.modules[__name__], "approve", return_value=True):
            key = apply(root, request, rules, state).split()[-1]
            updated = read(note)
            assert updated != original
            note.write_bytes(b"another edit")
            try:
                undo(root, key, state)
            except ValueError:
                assert read(note) == b"another edit"
            else:
                raise AssertionError("Conflicting undo succeeded")
            note.write_bytes(updated)
            undo(root, key, state)
            assert read(note) == original
    print("PASS cancellation, conflict and restoration on temporary files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    subs = parser.add_subparsers(dest="action")
    for name in ("inspect", "apply", "undo"):
        sub = subs.add_parser(name)
        sub.add_argument("root", type=Path)
        if name == "undo":
            sub.add_argument("id")
        else:
            sub.add_argument("change", type=Path)
            sub.add_argument("policy", type=Path)
    args = parser.parse_args()
    state = Path.home() / ".starlotus" / "reviews"
    try:
        if args.self_test:
            self_test()
        elif args.action == "inspect":
            print(json.dumps(checked(args.root, load(args.change), load(args.policy))[-1], indent=2))
        elif args.action == "apply":
            print(apply(args.root, args.change, args.policy, state))
        elif args.action == "undo":
            print(undo(args.root, args.id, state))
        else:
            parser.error("Select inspect, apply or undo")
    except (ValueError, OSError, KeyError, EOFError, TypeError, RecursionError) as exc:
        parser.error(str(exc))
