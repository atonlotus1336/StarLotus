"""Read-only progress for private diaries, daily counters and a prospective roster."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import field_sessions


def readonly(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("expected a regular private database")
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def progress(diary=None, activity=None, roster=None):
    result = dict(ordinary=None, activity=None, submitted=None, target=300)
    if diary is not None:
        with closing(readonly(diary)) as db:
            hosts = field_sessions.report(db)["hosts"]
        ordinary = {}
        for name, row in hosts.items():
            if not (row["closed"] or row["open"] or row["excluded"]):
                continue
            arms = {}
            for arm, models in row["arms"].items():
                if arm not in field_sessions.ARMS:
                    raise ValueError("unrecognized arm")
                groups = list(models.values())
                total = sum(x["sessions"] for x in groups)
                available = total - sum(x["choices"]["unavailable"] for x in groups)
                voluntary = sum(x["choices"]["voluntary"] for x in groups)
                arms[arm] = dict(sessions=total, available=available, voluntary=voluntary,
                                 rate=voluntary / available if available else None,
                                 passed=sum(x["outcomes"]["passed"] for x in groups),
                                 elapsed_seconds=sum(x["elapsed_seconds"] for x in groups),
                                 review_seconds=sum(x["review_seconds"] for x in groups))
            ordinary[name] = dict(closed=row["closed"], remaining=row["remaining"],
                                  comparable_models=len(row["comparable_models"]), arms=arms)
        result["ordinary"] = ordinary
    if activity is not None:
        with closing(readonly(activity)) as db:
            calls, hits, automatic = db.execute("""SELECT coalesce(sum(calls),0),
                coalesce(sum(hits),0),coalesce(sum(CASE WHEN tool='auto_context' THEN calls
                ELSE 0 END),0) FROM counts""").fetchone()
        result["activity"] = dict(calls=calls, hits=hits, automatic=automatic)
    if roster is not None:
        rows = json.loads(roster.read_bytes())
        if not isinstance(rows, list) or any(not isinstance(r, dict) or
                not isinstance(r.get("issue_url"), str) or not r["issue_url"].strip() for r in rows):
            raise ValueError("invalid roster")
        if len({r["issue_url"].strip().casefold() for r in rows}) != len(rows):
            raise ValueError("duplicate submission")
        result["submitted"] = len(rows)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("diary", "activity", "roster"):
        cli.add_argument("--" + key, type=Path)
    print(json.dumps(progress(**vars(cli.parse_args())), indent=2))
