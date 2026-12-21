"""Host-owned, reversible profile selection for one authenticated project session."""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import re
from threading import Lock


class Blocked(ValueError):
    """Stop the operation. Never fall back to an unrestricted tool."""


def require(test, reason):
    if not test:
        raise Blocked(reason)


def name(key):
    require(type(key) is str and re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", key), "invalid_name")
    return key


def text(value, limit):
    require(type(value) is str and 0 < len(value) <= limit and value.isprintable()
            and value == value.strip(), "invalid_text")
    return value


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate_key")
        result[key] = value
    return result


def parse(raw):
    require(type(raw) is bytes and len(raw) <= 65536, "invalid_input")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(type(data) is dict and set(data) == {"version", "profiles"}
            and type(data["version"]) is int and data["version"] == 1, "invalid_version")
    rows = data["profiles"]
    require(type(rows) is dict and 1 <= len(rows) <= 32, "invalid_profiles")
    for key, row in rows.items():
        name(key)
        require(type(row) is dict and set(row) == {"role", "tools"}, "invalid_fields")
        text(row["role"], 240)
        tools = row["tools"]
        require(type(tools) is dict and len(tools) <= 64, "invalid_tools")
        for tool, policy in tools.items():
            name(tool)
            require(policy in ("allow", "ask"), "invalid_policy")
    return rows


def difference(rows, before, after):
    require(name(after) in rows, "unknown_profile")
    previous = {} if before is None else rows[name(before)]["tools"]
    current = rows[after]["tools"]
    return dict(previous=before, profile=after, role=rows[after]["role"],
                added=sorted(current.keys() - previous.keys()),
                removed=sorted(previous.keys() - current.keys()),
                changed={k: [previous[k], current[k]] for k in sorted(previous.keys() & current.keys())
                         if previous[k] != current[k]}, tools=current.copy())


class Profiles:
    """Create a fresh instance for each user, project and session. Keep it in trusted code."""

    def __init__(self, raw, *, mode="auto"):
        require(mode in ("auto", "on", "watch", "off"), "invalid_mode")
        self._rows = parse(raw)
        self._mode = mode
        self._current = self._previous = self._handle = None
        self._notes = {}
        self._lock = Lock()
        self._closed = False

    @contextmanager
    def _guard(self, handle):
        require(self._lock.acquire(blocking=False), "busy")
        try:
            require(not self._closed, "closed")
            require(handle is self._handle, "stale_handle")
            yield
        finally:
            self._lock.release()

    def preview(self, handle, target):
        with self._guard(handle):
            return difference(self._rows, self._current, target)

    def _activate(self, target, approve):
        require(self._mode in ("auto", "on"), "inactive")
        require(target != self._current, "already_active")
        change = difference(self._rows, self._current, target)
        require(callable(approve) and approve(change) is True, "switch_denied")
        self._previous, self._current = self._current, target
        self._handle = object()
        return self._handle

    def switch(self, handle, target, *, approve=None):
        with self._guard(handle):
            return self._activate(target, approve)

    def revert(self, handle, *, approve=None):
        with self._guard(handle):
            require(self._previous is not None, "no_previous_profile")
            previous = self._previous
            fresh = self._activate(previous, approve)
            self._previous = None
            return fresh

    def _active(self):
        require(self._current is not None, "no_profile")
        return self._rows[self._current]

    def view(self, handle):
        with self._guard(handle):
            row = self._active()
            return dict(profile=self._current, role=row["role"], tools=row["tools"].copy())

    def remember(self, handle, key, value):
        with self._guard(handle):
            self._active()
            notes = self._notes.setdefault(self._current, {})
            require(name(key) in notes or len(notes) < 64, "notes_full")
            notes[key] = text(value, 512)

    def recall(self, handle, key):
        with self._guard(handle):
            self._active()
            return self._notes.get(self._current, {}).get(name(key))

    def invoke(self, handle, tool, *, authorize=None, confirm=None, run=None):
        """Use trusted synchronous callbacks bound to one exact, immutable host request."""
        with self._guard(handle):
            policy = self._active()["tools"].get(name(tool))
            require(policy in ("allow", "ask"), "tool_denied")
            require(callable(run) and callable(authorize)
                    and authorize(self._current, tool) is True, "host_denied")
            if policy == "ask":
                require(callable(confirm) and confirm(self._current, tool) is True, "confirmation_required")
                require(authorize(self._current, tool) is True, "host_denied")
            return run(self._current, tool)

    def close(self):
        require(self._lock.acquire(blocking=False), "busy")
        try:
            self._closed = True
            self._notes.clear()
            self._current = self._previous = self._handle = None
        finally:
            self._lock.release()


def demo():
    """Only local sample callbacks. No files, accounts or workers are changed."""
    pool = Profiles(Path(__file__).with_name("example.json").read_bytes())
    seen = []

    def approve(change):
        return change["profile"] in ("writer", "reviewer")

    def attempt(handle, tool):
        try:
            pool.invoke(handle, tool, authorize=lambda p, t: t != "publish",
                        run=lambda p, t: seen.append((p, t)))
            return "sample_called"
        except Blocked as exc:
            return str(exc)

    writer = pool.switch(None, "writer", approve=approve)
    pool.remember(writer, "page", "Tighten the opening line.")
    first = dict(pool.view(writer), note=pool.recall(writer, "page"), edit=attempt(writer, "edit"))
    preview = pool.preview(writer, "reviewer")
    reviewer = pool.switch(writer, "reviewer", approve=approve)
    require(pool.recall(reviewer, "page") is None, "memory_leak")
    pool.remember(reviewer, "page", "Check the caption against the drawing.")
    second = dict(pool.view(reviewer), note=pool.recall(reviewer, "page"),
                  edit=attempt(reviewer, "edit"), comment=attempt(reviewer, "comment"))
    restored = pool.revert(reviewer, approve=approve)
    final = dict(pool.view(restored), note=pool.recall(restored, "page"),
                 old_request=attempt(writer, "edit"), edit=attempt(restored, "edit"))
    require(final["note"] == first["note"] and final["old_request"] == "stale_handle"
            and second["edit"] == "tool_denied" and second["comment"] == "confirmation_required"
            and seen == [("writer", "edit"), ("writer", "edit")], "check_failed")
    pool.close()
    return dict(simulation=True, preview=preview, steps=[first, second, final])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test", action="store_true")
    action.add_argument("--demo", action="store_true")
    action.add_argument("--check", type=Path, metavar="FILE")
    action.add_argument("--preview", nargs=3, metavar=("FILE", "FROM", "TO"))
    args = parser.parse_args()
    try:
        if args.demo or args.self_test:
            result = demo()
        else:
            path = args.check or Path(args.preview[0])
            require(path.is_file() and not path.is_symlink(), "invalid_file")
            with path.open("rb") as source:
                rows = parse(source.read(65537))
            if args.check:
                result = {"profiles": sorted(rows)}
            else:
                _, before, after = args.preview
                require(before in rows, "unknown_profile")
                result = difference(rows, before, after)
    except (OSError, ValueError, RecursionError):
        parser.error("Profile check failed. Check the trusted file and profile names.")
    print("PASS" if args.self_test else json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
