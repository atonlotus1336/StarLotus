"""Validate an independently reviewed, post-freeze issue roster offline. No network calls."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

LANGUAGES = ("Python", "JavaScript/TypeScript", "Go", "Rust", "C#")


def moment(value):
    time = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if time.utcoffset() is None:
        raise ValueError("timestamp requires offset")
    return time


def freeze(protocol, issues, prior):
    """Reject collisions, recycled pilot cases, dated proxies and incomplete controls."""
    since = moment(protocol["frozen_at"])
    until = moment(protocol["closed_at"])
    if (not prior or len(issues) < max(300, protocol["minimum"]) or until <= since
            or not re.fullmatch("[a-f0-9]{64}",protocol["runner_sha256"])):
        raise ValueError("invalid freeze or missing exposure ledger")
    seen = {r[k] for r in prior for k in ("fix","inputs","issue_url","base") if r.get(k)}
    languages = set()
    for item in issues:
        repo = item["repo"]
        url = item["issue_url"]
        keys = [item[k] for k in ("fix","base","inputs","issue_url")]
        if (not re.fullmatch(r"[\w.-]+/[\w.-]+",repo)
                or not re.fullmatch(r"https://github\.com/"+re.escape(repo)+r"/issues/[1-9]\d*",url)
                or not since < moment(item["opened_at"]) < moment(item["fixed_at"]) <= until
                or not all(re.fullmatch("[0-9a-f]{40}", v) for v in keys[:2])
                or not all(re.fullmatch("[0-9a-f]{64}",item[k])
                           for k in ("inputs","grading_sha256","original_issue_sha256"))
                or len(set(keys)) != len(keys) or seen.intersection(keys)
                or item["language"] not in LANGUAGES or not item["reviewer"].strip()
                or item["review_status"] != "accepted" or item["security_sensitive"] is not False
                or item["counts"]["base_fail"] < 1 or item["counts"]["base_pass"] < 1
                or item["counts"]["reference_fail"] != 0
                or item["counts"]["reference_pass"] != sum(item["counts"][k] for k in ("base_fail","base_pass"))):
            raise ValueError("ineligible or reused issue")
        seen.update(keys)
        languages.add(item["language"])
    if languages != set(LANGUAGES):
        raise ValueError("missing language")
    data = json.dumps(dict(protocol=protocol,issues=issues,prior=prior),sort_keys=True).encode()
    return dict(count=len(issues), sha256=hashlib.sha256(data).hexdigest(),
                provenance="reviewer attestation, not independently authenticated")


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ("protocol","issues","prior"):
        cli.add_argument(name,type=Path)
    args=cli.parse_args()
    print(json.dumps(freeze(*(json.loads(p.read_bytes()) for p in
                              (args.protocol,args.issues,args.prior))),indent=2))
