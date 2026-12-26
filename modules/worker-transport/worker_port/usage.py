"""Read-only, per-job local usage and diagnostics without raw inputs or outputs."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from .contracts import LedgerError


def report(database, job_id):
    path = Path(database)
    if path.is_symlink() or not path.is_file():
        raise LedgerError("expected an existing local ledger")
    uri = path.resolve(strict=True).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=3)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        if not db.execute("SELECT 1 FROM starlotus_local_v1").fetchone():
            raise LedgerError("expected a local ledger")
        if not db.execute("SELECT 1 FROM jobs WHERE job_id=?", (job_id,)).fetchone():
            raise LedgerError("unknown job")
        counts = Counter()
        elapsed = 0
        for kind, payload in db.execute(
                "SELECT kind,payload FROM local_events WHERE job_id=? ORDER BY rowid", (job_id,)):
            counts[kind] += 1
            if kind == "worker_run":
                run = json.loads(payload)
                elapsed += run["elapsed_ms"]
                counts["run_" + run["outcome"]] += 1
        open_grants = db.execute("SELECT count(*) FROM local_grants WHERE job_id=? AND claimed=0",
                                 (job_id,)).fetchone()[0]
    incomplete = counts["claimed"] - counts["handler_returned"] - counts["handler_failed"]
    missing = counts["worker_started"] - counts["worker_run"]
    return {"grants": counts["granted"], "open_grants": open_grants, "revoked": counts["revoked"],
            "calls": counts["claimed"], "failed_calls": counts["handler_failed"],
            "unresolved_calls": incomplete, "worker_attempts": counts["worker_started"],
            "worker_errors": counts["run_error"], "timeouts": counts["run_timeout"],
            "unresolved_runs": missing, "elapsed_ms": elapsed,
            "needs_review": bool(incomplete or missing or counts["handler_failed"]
                                 or counts["run_error"] or counts["run_timeout"])}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("job")
    args = parser.parse_args()
    print(json.dumps(report(args.database, args.job), indent=2))
