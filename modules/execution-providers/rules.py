"""Read one owner policy at every handoff. Only the host chooses mirror paths."""
import json
import os
from pathlib import Path
import stat
import tempfile

START = "<!-- BEGIN shared provider rules -->"
END = "<!-- END shared provider rules -->"


def _unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("Duplicate policy key")
    return dict(items)


def _file(path):
    if path.resolve(strict=True) != path or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError("Expected a direct owner-controlled file")
    return path.read_bytes()


def _replace(path, before, after):
    if _file(path) != before:
        raise ValueError("Mirror changed during synchronization")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(after)
            f.flush()
            os.fsync(f.fileno())
            f.close()
            os.chmod(temp, stat.S_IMODE(path.stat().st_mode))
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


class SharedRules:
    def __init__(self, source, mirrors=()):
        self.source = Path(source).absolute()
        self.mirrors = tuple(Path(p).absolute() for p in mirrors)
        if len(set((self.source,) + self.mirrors)) != 1 + len(self.mirrors):
            raise ValueError("Use distinct owner paths")

    def sync(self):
        raw = _file(self.source)
        policy = json.loads(raw.decode("utf8"), object_pairs_hook=_unique)
        if type(policy) is not dict or set(policy) != {"deny", "instructions"}:
            raise ValueError("Expected only deny and instructions")
        deny, text = policy["deny"], policy["instructions"]
        if type(deny) is not list or any(x not in ("prime", "omp", "orca", "herdr") for x in deny):
            raise ValueError("Unknown provider restriction")
        if not isinstance(text, str) or any(m in text for m in (START, END, "\r", "\0")):
            raise ValueError("Invalid shared instructions")
        pending = []
        for path in self.mirrors:
            before = _file(path)
            lines = before.decode("utf8").splitlines(keepends=True)
            if any(before.count(m.encode()) != 1 for m in (START, END)):
                raise ValueError("Opt in with exactly one managed block")
            markers = [line.rstrip("\r\n") for line in lines]
            first, last = markers.index(START), markers.index(END)
            if first >= last:
                raise ValueError("Reversed block")
            newline = "\r\n" if lines[first].endswith("\r\n") else "\n"
            body = (text.rstrip("\n") + "\n").replace("\n", newline) if text else ""
            after = ("".join(lines[:first+1]) + body + "".join(lines[last:])).encode()
            if before != after:
                pending.append((path, before, after))
        done = []
        try:
            for item in pending:
                _replace(*item)
                done.append(item)
            if _file(self.source) != raw:
                raise ValueError("Policy changed during synchronization")
        except Exception:
            for path, before, after in reversed(done):
                _replace(path, after, before)
            raise
        return frozenset(deny)

    def allows(self, offer):
        try:
            return offer["provider"] not in self.sync()
        except (OSError, ValueError, KeyError, TypeError, RuntimeError):
            return False
