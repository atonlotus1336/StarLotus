"""Independent host-side acceptance of exact file changes in a collected worktree."""
from pathlib import Path
import hashlib
import re

from .contracts import LedgerError


def verify_changes(transport, binding, expected, *, check=None):
    """Trust the host's expected {relative path: (sha256, Git mode)}, never worker status."""
    if not isinstance(expected, dict) or not expected:
        raise LedgerError("host expectations required")
    plan = {}
    for name, pair in expected.items():
        if (not isinstance(pair, (tuple, list)) or len(pair) != 2
                or not isinstance(pair[0], str) or not re.fullmatch("[a-f0-9]{64}", pair[0])
                or pair[1] not in ("100644", "100755")):
            raise LedgerError("invalid expected content or mode")
        plan[name] = tuple(pair)
    state = transport.reconnect(binding)
    receipt = state["receipt"]
    if state["lifecycle"] != "ready" or set(plan) - set(receipt["declared_paths"]):
        raise LedgerError("binding not ready or expectations outside scope")
    before = transport.collect(binding)
    if (before["files"] != {k: v[0] for k, v in plan.items()}
            or before["file_modes"] != {k: v[1] for k, v in plan.items()}):
        raise LedgerError("unexpected changes, bytes or file modes")
    root = Path(receipt["worktree"])
    for name, (digest, _) in plan.items():
        with (root / name).open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != digest:
                raise LedgerError("independent read differed")
    if check is not None and check(root) is not True:
        raise LedgerError("independent check failed")
    after = transport.collect(binding)
    if any(before[k] != after[k] for k in before if k != "collected_at"):
        raise LedgerError("evidence changed during verification")
    return {"binding_id": binding, "snapshot_sha256": before["snapshot_sha256"],
            "files_verified": len(plan), "check_passed": check is not None,
            "import_authorized": False}
