"""Offline inspection of one run and optional Machine Roles profiles. No network or writes."""
import argparse
import json
from pathlib import Path
import re

LABEL = re.compile(r"[A-Za-z0-9_-]{1,64}")
LIMIT = 2_000_000
EVENTS = {"model", "tool", "review", "error", "request", "start", "deny", "finish", "unknown"}
DEMO = [
    {"ms": 0, "event": "model", "tokens_in": 250, "tokens_out": 42},
    {"ms": 30, "event": "request", "worker": "one"},
    {"ms": 50, "event": "start", "worker": "one"},
    {"ms": 80, "event": "request", "worker": "two"},
    {"ms": 90, "event": "deny", "worker": "two"},
]


def require(condition):
    if not condition:
        raise ValueError("invalid input")


def load_text(path):
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    require(0 < len(data) <= LIMIT)
    return data.decode("utf-8-sig")


def unique(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj))
    return obj


def read_json(text):
    return json.loads(text, object_pairs_hook=unique)


def check_layout(files):
    expected = read_json(load_text(Path(__file__).with_name("topology-profiles.json")))["profiles"]
    ids = set()
    owners = enabled = 0
    for path in files:
        row = read_json(load_text(path))
        require(isinstance(row, dict) and type(row["schema_version"]) is int and row["schema_version"] == 1)
        name, role = row["machine_id"], row["role"]
        require(LABEL.fullmatch(name) and name.casefold() not in ids)
        ids.add(name.casefold())
        require(role in expected and type(row["enabled"]) is bool)
        profile = row["profile"]
        require(isinstance(profile, dict))
        # Compare policy fields strictly. A bool and an integer are distinct in JSON.
        for key in ("storage_authority", "home_disk_access", "remote_verification_required",
                    "gateway", "dashboard"):
            require(json.dumps(profile[key], sort_keys=True) == json.dumps(expected[role][key], sort_keys=True))
        owners += int(profile["storage_authority"])
        enabled += int(row["enabled"])
    require(owners == 1)
    return ids, {"machines": len(ids), "storage_owners": owners, "enabled": enabled,
                 "scope": "declared roles only", "connectivity_tested": False}


def inspect(rows, machines):
    totals = dict.fromkeys(("model", "tool", "review", "error", "tokens_in", "tokens_out"), 0)
    previous = -1
    states = {}
    timeline = []
    started = False
    for number, row in enumerate(rows, 1):
        require(isinstance(row, dict) and number <= 10000)
        event, ms = row["event"], row["ms"]
        require(event in EVENTS and type(ms) is int and previous <= ms and 0 <= ms < 2**63)
        previous = ms
        if "machine" in row:
            require(LABEL.fullmatch(row["machine"]))
            require(not machines or row["machine"].casefold() in machines)
        allowed = {"event", "ms", "machine"}
        if event in totals:
            totals[event] += 1
            if event == "model":
                for key in ("tokens_in", "tokens_out"):
                    allowed.add(key)
                    count = row.get(key, 0)
                    require(type(count) is int and 0 <= count < 2**63)
                    totals[key] += count
        else:
            allowed.add("worker")
            key = row["worker"]
            require(LABEL.fullmatch(key))
            before = states.get(key)
            if event == "request":
                require(before is None)
            elif event == "unknown":
                require(before in ("request", "start"))
            elif event == "finish":
                require(before == "start")
            else:
                require(before == "request")
            states[key] = event
            started |= event == "start"
        require(set(row) <= allowed)
        timeline.append({"ms": ms, "event": event})
    require(timeline)
    values = set(states.values())
    if totals["error"] or values & {"unknown", "start", "request"} or (started and "deny" in values):
        status = "HOLD"
    elif values == {"deny"}:
        status = "REFUSED_BEFORE_START"
    else:
        status = "OBSERVED"
    return {"status": status, "elapsed_ms": previous - timeline[0]["ms"],
            "events": len(timeline), "workers": len(states), "totals": totals,
            "recent": timeline[-20:], "retry_authorized": False}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group()
    source.add_argument("--events", type=Path, help="One chronological JSON object per line")
    source.add_argument("--demo", action="store_true", help="Show a partial launch")
    cli.add_argument("--machine", type=Path, action="append", default=[], help="Repeat for each role file")
    args = cli.parse_args()
    if not (args.demo or args.events or args.machine):
        cli.error("supply --machine, --events or --demo")
    result = {"status": "LAYOUT_CHECKED"}
    try:
        machines = set()
        if args.machine:
            machines, result["layout"] = check_layout(args.machine)
        if args.demo or args.events:
            rows = DEMO if args.demo else (read_json(line) for line in load_text(args.events).splitlines())
            result.update(inspect(rows, machines))
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        print(json.dumps({"status": "INVALID", "detail": "Check role files and event schema. No action taken."}))
        return 2
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "HOLD" else 0


if __name__ == "__main__":
    raise SystemExit(main())
