"""Match fresh host evidence to a single explicitly enrolled sandbox."""
from pathlib import Path
import re
import secrets
import stat

FIELDS = ("provider", "role", "harness", "runtime", "identity", "lane")
CHECKS = ("rootless", "isolated", "resources_ready", "cleanup_ready", "enabled")


def _direct(path):
    return (path.resolve(strict=True) == path and path.is_dir()
            and not getattr(path.stat(), "st_file_attributes", 0)
            & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


class Sandbox:
    """The owner chooses the scope, root and image. The host resolves each job."""

    def __init__(self, scope, root, image, inspect, *, confirmed=False):
        if (confirmed is not True or set(scope) != set(FIELDS)
                or not all(type(x) is str and x.strip() and "*" not in x for x in scope.values())
                or not callable(inspect) or not re.fullmatch(r"sha256:[0-9a-f]{64}", image)):
            raise ValueError("Confirm one exact scope and pinned image")
        self.root = Path(root).absolute()
        if not _direct(self.root):
            raise ValueError("Use a direct workspace root")
        self.scope, self.image, self.inspect = dict(scope), image, inspect

    def allows(self, offer):
        try:
            if any(offer.get(k) != v for k, v in self.scope.items()):
                return False
            challenge = secrets.token_hex(16)
            state = self.inspect(offer["job"], challenge)
            if (state["challenge"] != challenge or state["job"] != offer["job"]
                    or state["image"] != self.image or state["scope"] != self.scope
                    or not all(state.get(key) is True for key in CHECKS)):
                return False
            path = Path(state["workspace"])
            return (path.is_absolute() and path != self.root and path.is_relative_to(self.root)
                    and _direct(self.root) and _direct(path))
        except (KeyError, TypeError, ValueError, RuntimeError, OSError):
            return False
