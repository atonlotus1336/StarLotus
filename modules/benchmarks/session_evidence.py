"""Join opted-in ordinary sessions to host counter deltas without reading transcripts."""
import argparse
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "marm")]
import activity
import field_sessions as diary

HOSTS = diary.HOSTS
IMPACT = ("changed", "confirmed", "unused", "unknown")


def snapshot(folder, host, session, first):
    switch, path = folder/"enabled", folder/"daily.sqlite"
    if (host not in HOSTS or not session or session.strip() != session or len(session) > 512
            or os.environ.get("STARLOTUS_NO_METRICS") or os.environ.get("PYTEST_CURRENT_TEST")
            or folder.is_symlink() or path.is_symlink() or switch.is_symlink() or not switch.is_file()):
        raise ValueError("disabled or missing stable session identifier")
    key = switch.read_bytes()
    days = (datetime.now(timezone.utc).date() - first).days
    if len(key) != 32 or not 0 <= days <= 31:
        raise ValueError("invalid switch or observation window")
    counts = [0, 0, 0]
    if path.exists():
        with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)) as db:
            for delta in range(days+1):
                day = (first+timedelta(days=delta)).isoformat()
                tag = hmac.new(key, "\0".join((host, day, session)).encode(), hashlib.sha256).hexdigest()
                for tool, calls, hits in db.execute(
                        "SELECT tool,calls,hits FROM counts WHERE day=? AND host=? AND session=?",
                        (day, host, tag)):
                    if tool not in activity.TOOLS or not 0 <= hits <= calls:
                        raise ValueError("bad counter")
                    counts[0] += calls
                    counts[1] += hits
                    if tool == "auto_context":
                        counts[2] += calls
    return hashlib.sha256(key).hexdigest(), counts


def start(db, folder, host, session, arm, model, *, setup=None, level=None):
    if setup not in (None, "essentials", "advanced") or level not in (None, "auto", "1", "2", "3", "4", "5"):
        raise ValueError("Unknown setup or task level")
    if level and not setup:
        raise ValueError("Record the installed setup with the level")
    first = datetime.now(timezone.utc).date()
    switch, counts = snapshot(folder, host, session, first)
    key = diary.alias(db, host, session)
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS observations(
            id TEXT PRIMARY KEY, day TEXT, switch TEXT, baseline TEXT,
            calls INTEGER, hits INTEGER, automatic INTEGER)""")
        diary.start(db, session, host, arm, "ordinary", model, True, joined=True)
        db.execute("INSERT INTO observations VALUES(?,?,?,?,NULL,NULL,NULL)",
                   (key, first.isoformat(), switch, json.dumps(counts)))
        if setup:
            db.execute("CREATE TABLE IF NOT EXISTS guidance(id TEXT PRIMARY KEY, setup TEXT, level TEXT)")
            db.execute("INSERT INTO guidance VALUES(?,?,?)", (key, setup, level or "none"))


def finish(db, folder, host, session, outcome, choice, seconds, citation, *,
           impact="unknown", rework=None):
    if (impact not in IMPACT or rework is not None and (type(rework) is not int or rework < 0)
            or choice in ("unused", "unavailable") and impact in ("changed", "confirmed")):
        raise ValueError("inconsistent decision or correction time")
    key = diary.alias(db, host, session)
    baseline = db.execute("SELECT day,switch,baseline FROM observations WHERE id=? AND calls IS NULL",
                          (key,)).fetchone()
    if not baseline:
        raise ValueError("missing or closed observation")
    day, previous, counts = baseline
    switch, current = snapshot(folder, host, session, date.fromisoformat(day))
    calls, hits, automatic = (new-old for new,old in zip(current, json.loads(counts)))
    if switch != previous or not (0 <= hits <= calls and 0 <= automatic <= calls):
        raise ValueError("activity reset or key changed")
    with db:
        written = db.execute("""UPDATE observations SET calls=?, hits=?, automatic=?
                                WHERE id=? AND calls IS NULL""", (calls, hits, automatic, key))
        if written.rowcount != 1:
            raise ValueError("concurrent close")
        diary.finish(db, session, host, outcome, choice, seconds, citation, joined=True)
        elapsed, = db.execute("SELECT elapsed FROM sessions WHERE id=?", (key,)).fetchone()
        if rework is not None and seconds + rework > elapsed:
            raise ValueError("review and correction exceed elapsed time")
        db.execute("CREATE TABLE IF NOT EXISTS impact(id TEXT PRIMARY KEY, decision TEXT, rework INTEGER)")
        db.execute("INSERT INTO impact VALUES(?,?,?)", (key, impact, rework))


def report(db):
    groups = {h: dict(closed=0, linked=0, without_linked_calls=0, remaining=diary.TARGET,
                      arms={}) for h in HOSTS}
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='observations'").fetchone():
        return groups
    measures = {}
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='impact'").fetchone():
        measures = {key:(decision,rework) for key,decision,rework in db.execute("SELECT * FROM impact")}
    guidance = {}
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='guidance'").fetchone():
        guidance = {key:(setup,level) for key,setup,level in db.execute("SELECT * FROM guidance")}
    models = {host:{} for host in HOSTS}
    for key, model, host, arm, calls, hits, auto, outcome, choice, elapsed, review, correct in db.execute(
            """SELECT id,model,host,arm,calls,hits,automatic,outcome,choice,elapsed,review,correct
               FROM sessions JOIN observations USING(id) WHERE kind='ordinary' AND normal_search=1
               AND elapsed IS NOT NULL AND calls IS NOT NULL"""):
        group = groups[host]
        group["closed"] += 1
        group["remaining"] = max(0, diary.TARGET-group["closed"])
        group["linked" if calls else "without_linked_calls"] += 1
        bucket = group["arms"].setdefault(arm, {})
        decision, rework = measures.get(key, ("unknown", None))
        models[host].setdefault(model, set()).add(arm)
        # Keep grouped totals within the original comparison arm. Never infer a missing setup.
        if key in guidance:
            setup, level = guidance[key]
            detail = bucket.setdefault("by_setup", {}).setdefault(setup, {}).setdefault(level, {})
            for name, count in dict(sessions=1, passed=int(outcome=="passed"), changed=int(decision=="changed"),
                                    direct_calls=calls-auto, review_seconds=review, seconds=elapsed,
                                    correction_seconds=rework or 0, measured=int(rework is not None)).items():
                detail[name] = detail.get(name, 0) + count
        for key,value in dict(sessions=1, calls=calls, hits=hits, automatic_calls=auto,
                              with_hit=int(hits > 0),
                              available=int(choice != "unavailable"),
                              voluntary_with_direct_call=int(choice == "voluntary" and calls > auto),
                              changed=int(decision == "changed"), confirmed=int(decision == "confirmed"),
                              changed_with_hit=int(decision == "changed" and hits > 0),
                              assessed=int(decision != "unknown"), corrections_measured=int(rework is not None),
                              correction_seconds=rework or 0,
                              passed=int(outcome=="passed"), unverified=int(outcome=="unverified"),
                              abandoned=int(outcome=="abandoned"), failed=int(outcome=="failed"),
                              voluntary=int(choice=="voluntary"), seconds=elapsed, review=review,
                              checked=int(correct is not None), correct=correct or 0).items():
            bucket[key] = bucket.get(key, 0) + value
    for host, group in groups.items():
        group["models_with_all_arms"] = sum(arms == set(diary.ARMS) for arms in models[host].values())
        for bucket in group["arms"].values():
            bucket["voluntary_rate"] = (bucket["voluntary"] / bucket["available"]
                                        if bucket["available"] else None)
    return groups


def audit(database, folder):
    """Separate reported outcomes from raw activity. Never infer sessions from calls."""
    if (database.is_symlink() or not database.is_file() or folder.is_symlink() or not folder.is_dir()
            or (folder / "daily.sqlite").is_symlink() or (folder / "enabled").is_symlink()):
        raise ValueError("expected a private diary and counter directory")
    if os.name == "posix" and database.stat().st_mode & 0o077:
        raise ValueError("session diary must be owner-only")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        verified = report(db)
        totals = {host: dict(enrolled=0, closed=0, linked=verified[host]["linked"],
                             calls=0, unlinked_calls=0, with_hit=0, changed_with_hit=0)
                  for host in HOSTS}
        for host, started, closed in db.execute(
                "SELECT host,count(*),count(elapsed) FROM sessions "
                "WHERE kind='ordinary' AND normal_search=1 GROUP BY host"):
            if host not in totals:
                raise ValueError("unknown diary host")
            totals[host].update(enrolled=started, closed=closed)
        for host, group in verified.items():
            for key in ("with_hit", "changed_with_hit"):
                totals[host][key] = sum(arm[key] for arm in group["arms"].values())
    for row in activity.summary(folder):
        if row["host"] not in totals:
            raise ValueError("unknown activity host")
        for key in ("calls", "unlinked_calls"):
            totals[row["host"]][key] += row[key]
    switch = folder / "enabled"
    return dict(counter_enabled=switch.is_file() and switch.stat().st_size == 32, hosts=totals)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("database", type=Path)
    subs = cli.add_subparsers(dest="command", required=True)
    subs.add_parser("report")
    inspect = subs.add_parser("audit", help="Read-only counts, separating activity from ordinary sessions")
    inspect.add_argument("folder", type=Path)
    begin = subs.add_parser("start")
    close = subs.add_parser("finish")
    for sub in (begin, close):
        sub.add_argument("folder", type=Path)
        sub.add_argument("host", choices=HOSTS)
        sub.add_argument("--ordinary", required=True, action="store_true",
                         help="attest ordinary coding with normal search available")
    begin.add_argument("arm", choices=diary.ARMS)
    begin.add_argument("model")
    begin.add_argument("--setup", choices=("essentials", "advanced"))
    begin.add_argument("--level", choices=("auto", "1", "2", "3", "4", "5"))
    close.add_argument("outcome", choices=diary.OUTCOMES)
    close.add_argument("choice", choices=diary.CHOICES)
    close.add_argument("review_seconds", type=int)
    close.add_argument("citation", choices=("correct", "wrong", "unchecked"))
    close.add_argument("--impact", choices=IMPACT, default="unknown")
    close.add_argument("--rework-seconds", type=int, help="correction time excluding review")
    args = cli.parse_args()
    if args.command == "audit":
        print(json.dumps(audit(args.database, args.folder), indent=2))
        return
    with closing(diary.connect(args.database)) as db:
        if args.command == "report":
            print(json.dumps(report(db), indent=2))
            return
        session = activity.session_id(args.host, os.environ)
        if args.command == "start":
            start(db, args.folder, args.host, session, args.arm, args.model,
                  setup=args.setup, level=args.level)
        else:
            finish(db, args.folder, args.host, session, args.outcome, args.choice,
                   args.review_seconds, args.citation, impact=args.impact, rework=args.rework_seconds)


if __name__ == "__main__":
    main()
