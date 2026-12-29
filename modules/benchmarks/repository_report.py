"""Export only public case IDs and counts. Recompute paired comparisons without inference."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from repository_study import ARMS, RETRY, MODELS, lock, protocol, sha
from repair_trial import unique

NAMES = ARMS + tuple(a+"_retry" for a in RETRY)
STATUSES = ("invalid", "unchanged", "restricted", "veto", "unscored", "unsolved", "regression", "success")
PROBES = ("invalid", "unscored", "reference_failed", "no_failure", "distinguishes")
FIELDS = ("file_hit", "line_hit", "target_edit", "accepted", "changed_trace", "changed_symbols",
          "changed_files", "changed_patch", "calls", "tokens", "ms", "vetoes", "fixed", "regressions")
PROJECTS = ("humanize", "pydash", "prettytable", "semver", "tomlkit")


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def require(ok):
    if not ok:
        raise ValueError("missing, inconsistent or unmatched study data")


def summarize(item, control):
    def symbols(record):
        return {(s["path"], n) for s in record["trace"] for n in s["symbols"]}
    calls = item["calls"]
    return [item["status"], int(item["file_hit"]), int(item["line_hit"]), int(item["target_edit"]),
            int(item["patch"] is not None), int(item["trace"] != control["trace"]),
            int(symbols(item) != symbols(control)), int(item["edited"] != control["edited"]),
            int(item["patch"] != control["patch"]), len(calls), sum(c["tokens"] for c in calls),
            sum(c["ms"] for c in calls), sum(c["status"] == "veto" for c in calls),
            item["fixed"] or 0, item["regressions"] or 0]


def export(root):
    rows = read(root/"cases.json")
    require((root/"protocol.json").is_file())
    plan = protocol(root, rows)
    data = dict(plan=plan, fields=["status", *FIELDS], arms=list(NAMES), roster=[], models={})
    for row in rows:
        data["roster"].append([row["repo"], row["base"], row["fix"], len(row["targets"])])
    for model in MODELS:
        folder = root/model.replace(":", "-")
        backend = read(folder/"backend.json")
        require(backend["plan"] == plan and backend["model"] == model)
        receipts = {sha(read(p)) for p in folder.glob("*.json") if p.name != "backend.json"}
        results = {}
        for row in rows:
            fix = row["fix"]
            frozen = read(folder/(fix+".choice"))
            scored = read(folder/(fix+".score"))
            require(frozen["plan"] == scored["plan"] == plan)
            decisions = scored["decisions"]
            require(set(decisions) == set(frozen["decisions"]) == set(NAMES))
            values = []
            for arm in NAMES:
                item = decisions[arm]
                choice = frozen["decisions"][arm]
                require(all(item[k] == v for k,v in choice.items()))
                calls = item["calls"]
                require(all(c["receipt"] in receipts for c in calls))
                retry = arm.endswith("_retry")
                if retry:
                    first = decisions[arm.removesuffix("_retry")]
                    require(first["calls"] == calls[:1] and first["trace"] == item["trace"])
                    require(len(calls) == (1 if first["patch"] else 2))
                else:
                    require(len(calls) == 1)
                require((item["patch"] is not None) == (calls[-1]["status"] == "parsed"))
                values.append(summarize(item, decisions["keyword_retry" if retry else "keyword"]))
            results[fix] = values
        data["models"][model] = dict(weights=backend["digest"], results=results)
    folder = root/MODELS[0].replace(":", "-")/"probes"
    data["probes"] = {}
    for _,_,fix,_ in data["roster"]:
        result = read(folder/(fix+".score"))
        require(result["capture"] == sha(read(folder/(fix+".json"))))
        data["probes"][fix] = result["status"]
    data["focus"] = {}
    folder = folder.parent/"focus"
    for _,_,fix,_ in data["roster"]:
        record = read(folder/(fix+".score"))
        data["focus"][fix] = [record["status"], *[int(record[k]) for k in ("file_hit","line_hit","target_edit")]]
    return data


def report(data):
    require(len(data["roster"]) == 30)
    require(data["arms"] == list(NAMES) and data["fields"] == ["status", *FIELDS])
    require(set(data["models"]) == set(MODELS) and re.fullmatch("[a-f0-9]{64}", data["plan"]))
    fixes, bases = set(), set()
    for repo, base, fix, count in data["roster"]:
        require(repo in PROJECTS and count in (1,2) and base != fix and fix not in fixes
                and base not in bases and re.fullmatch("[a-f0-9]{40}", base)
                and re.fullmatch("[a-f0-9]{40}", fix))
        fixes.add(fix)
        bases.add(base)
    require(fixes and fixes == set(data["probes"]) and set(data["probes"].values()) <= set(PROBES))
    require(set(data["focus"]) == fixes)
    focus = Counter()
    for status, *bits in data["focus"].values():
        require(status in STATUSES and len(bits) == 3 and all(type(n) is int and n in (0,1) for n in bits))
        require(bits[1] <= bits[0] and bits[2] <= bits[0])
        focus[status] += 1
        focus.update(dict(zip(FIELDS[:3], bits)))
    totals = {a: Counter() for a in NAMES}
    outcomes = {}
    locations = {}
    for model, record in data["models"].items():
        require(re.fullmatch("[a-f0-9]{64}", record["weights"]) and set(record["results"]) == fixes)
        counts = Counter()
        for fix, measurements in record["results"].items():
            require(len(measurements) == len(NAMES))
            for arm, values in zip(NAMES, measurements):
                status, *numbers = values
                require(status in STATUSES and len(numbers) == len(FIELDS)
                        and all(type(n) is int and n >= 0 for n in numbers)
                        and all(n <= 1 for n in numbers[:8]))
                m = dict(zip(FIELDS, numbers))
                pair = "keyword_retry" if arm.endswith("_retry") else "keyword"
                baseline = measurements[NAMES.index(pair)][0]
                require(m["calls"] == (2 if arm.endswith("_retry") and
                        not measurements[NAMES.index(arm.removesuffix("_retry"))][4] else 1))
                require(m["vetoes"] <= m["calls"] and m["line_hit"] <= m["file_hit"]
                        and m["target_edit"] <= m["accepted"] and m["tokens"] > 0)
                require((status == "regression") == bool(m["regressions"]))
                if status != "unscored":
                    require(bool(m["accepted"]) == (status in ("unsolved","regression","success")))
                if arm == pair:
                    require(not any(numbers[4:8]))
                loc = (fix, arm.removesuffix("_retry"))
                require(locations.setdefault(loc, numbers[:2]) == numbers[:2])
                counts[status] += 1
                totals[arm].update(m)
                totals[arm].update(["attempts", status])
                totals[arm]["wins"] += int(status == "success" and baseline != "success")
                totals[arm]["losses"] += int(status != "success" and baseline == "success")
        outcomes[model] = dict(counts)
    return dict(focus=dict(focus), cases=len(fixes), repositories=len(set(r[0] for r in data["roster"])),
                multifile=sum(r[3] == 2 for r in data["roster"]),
                probes=dict(Counter(data["probes"].values())), models=outcomes,
                arms={a:dict(counts) for a,counts in totals.items()})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("--export-from", type=Path)
    args = cli.parse_args()
    if args.export_from:
        payload = export(args.export_from)
        report(payload)
        lock(args.data, payload)
    print(json.dumps(report(read(args.data)), indent=2, sort_keys=True))
