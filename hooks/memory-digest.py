#!/usr/bin/env python
"""SessionStart hook — read-on-write digest reader (context-savings).
Emits a recent-memory snapshot as additionalContext. Reads a JSON snapshot by default.
Optional refresh runs in a bounded child process. Fail-open: missing/unreadable -> emit nothing.
Bootstrap rewrites __STORE__ to your store path."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CANON = Path(os.environ.get("MEMORYWEAVER_DATA_DIR") or "__STORE__")
DIGEST = CANON / "recent-digest.json"
MAX = 8


def refresh_if_due() -> bool:
    """Opt in per host. Never run a shell or import code from the project."""
    raw = os.environ.get("STARLOTUS_DIGEST_REFRESH_SECONDS", "0")
    if raw == "0":
        return True
    if not raw.isascii() or not raw.isdecimal() or len(raw) > 9 or int(raw) < 60:
        return False
    if not CANON.is_absolute() or not CANON.is_dir():
        return False

    def fresh():
        try:
            return 0 <= time.time() - DIGEST.stat().st_mtime < int(raw)
        except FileNotFoundError:
            return False

    if fresh():
        return True
    # Use the installed package or the trusted system directory beside this hook.
    system = Path(__file__).resolve().parents[1] / "system"
    run = ("import sys; "
           "sys.path.insert(0,sys.argv[1]) if sys.argv[1] else None; "
           "from memoryweaver.digest import write_recent_digest; "
           "write_recent_digest(n=8)")
    with (CANON / ".digest-refresh.lock").open("a+b") as lock:
        # A concurrent reader can skip this session instead of delaying startup.
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.lockf(lock, fcntl.LOCK_EX | fcntl.LOCK_NB, 1, 0)
        if not fresh():
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-c", run,
                 str(system) if (system / "memoryweaver/digest.py").is_file() else ""],
                env={**os.environ, "MEMORYWEAVER_DATA_DIR": str(CANON)},
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=8, check=False,
            )
            if result.returncode:
                return False
        return fresh()


def main() -> None:
    try:
        sys.stdin.read()
    except Exception:
        pass
    try:
        if not refresh_if_due() or not DIGEST.exists():
            return
        payload = json.loads(DIGEST.read_text(encoding="utf-8"))
        stubs = (payload.get("stubs") or [])[:MAX]
        if not stubs:
            return
        lines = ["MemoryWeaver — %d recent memories (read-on-write digest). "
                 "Use memory_stub_list / memory_recall for more; memory_fetch <id> for full text:" % len(stubs)]
        for s in stubs:
            conf = (s.get("confidence") or "?")[:3]
            proj = s.get("project") or "-"
            gist = (s.get("gist") or "").strip()
            ik = (s.get("identity_key") or "")[:12]
            lines.append(f"- ({conf}/{proj}) {gist}  ·{ik}")
        out = {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                      "additionalContext": "\n".join(lines)}}
        sys.stdout.write(json.dumps(out, ensure_ascii=False))
    except Exception:
        pass


if __name__ == "__main__":
    main()
