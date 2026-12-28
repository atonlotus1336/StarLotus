"""Count a bounded intake snapshot without printing issue IDs or treating closure as approval."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re


def moment(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("missing timezone")
    return parsed.astimezone(timezone.utc)


def summarize(snapshots, cutoff):
    start = moment(cutoff)
    reports = {}
    for snapshot in snapshots:
        for row in snapshot.get("candidates", snapshot.get("rows", [])):
            opened = moment(row.get("opened_at") or row["created"])
            url = row.get("issue_url") or row["url"]
            if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+/issues/[1-9]\d*", url):
                raise ValueError("expected a public issue URL")
            if opened <= start:
                continue
            key = url.casefold()
            if key in reports and reports[key][0] != opened:
                raise ValueError("inconsistent opening time")
            closed = bool(row.get("closed_at") or row.get("closed"))
            reports[key] = (opened, closed)
    ordered = sorted(reports, key=lambda key: (reports[key][0], key))
    return dict(candidates=len(ordered), closed=sum(reports[key][1] for key in ordered),
                scope="Unique reports in supplied snapshots. Eligibility and review unknown.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cutoff", required=True)
    cli.add_argument("snapshots", nargs="+", type=Path, help="oldest snapshot first")
    args = cli.parse_args()
    print(json.dumps(summarize([json.loads(p.read_bytes().decode("utf-8-sig"))
                                for p in args.snapshots], args.cutoff), indent=2))
