"""Paired shared vs level-specific guidance. Offline replay by default."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from level_components import a, bench, corpus, engine, score

ORIGINAL = bench.ROOT / "docs/LEVEL-PROFILES.jsonl"
DEFAULT = bench.ROOT / "docs/LEVEL-PROFILES-V2.jsonl"
# Keep historical prompts reproducible without exposing legacy settings to hosts.
V1_PROFILES = (
    (128, 512, "Lead with the answer. Use one short sentence when enough."),
    (256, 768, "Give the result, the boundary checked and any untested case."),
    (384, 1280, "Lead with the finding. Cite the source and state any evidence gap."),
    (640, 1792, "Lead with the regression risk. Give the failing case and passing control."),
    (896, 2560, "Order changes by dependency. Include integration checks and a rollback point."),
)

OPTIONS = dict(num_ctx=4096, temperature=0, seed=317)
# Short, open text without schema enforcement. Check only requested markers and order.
REPORTS = (
    ("Reply with only the current state. The state is READY.", r"READY"),
    ("Return just the active code. The active code is K17.", r"K17"),
    ("Summarize the check in one line using both labels. AT_LIMIT passed and ABOVE_LIMIT failed.",
     r"[^\n]*\bAT_LIMIT\b[^\n]*\bABOVE_LIMIT\b[^\n]*"),
    ("Give the test status on one line in this order. EDGE passed. LARGE is untested. Keep both IDs.",
     r"[^\n]*\bEDGE\b[^\n]*\bLARGE\b[^\n]*"),
    ("Cite cache.py then name its lookup function fetch_key. Keep both identifiers.",
     r".*\bcache\.py\b.*\bfetch_key\b.*"),
    ("Cite queue.py then name the missing symbol pop_tail. Keep both identifiers.",
     r".*\bqueue\.py\b.*\bpop_tail\b.*"),
    ("Report the regression case BAD_8 then the passing control GOOD_7 by ID.",
     r".*\bBAD_8\b.*\bGOOD_7\b.*"),
    ("State the failed check COLD then the passing control WARM. Use those labels.",
     r".*\bCOLD\b.*\bWARM\b.*"),
    ("List the stages and rollback in order. STORE must precede API. RESTORE is the rollback. Keep labels.",
     r".*\bSTORE\b.*\bAPI\b.*\bRESTORE\b.*"),
    ("List the migration steps with labels. BUILD precedes SWITCH. Finish with the recovery label UNDO.",
     r".*\bBUILD\b.*\bSWITCH\b.*\bUNDO\b.*"),
)


def schedule(folder, reverse, schema=2):
    rows, _, reader, index = corpus(folder)
    cases = []
    for key, query, args, broken, reference, axes, _, _ in rows:
        task = (key, query, args, broken, reference, list(product(*axes)))
        if score(task, reference) != "pass" or score(task, broken) != "wrong":
            raise ValueError("Invalid controls")
        notes = [hit["excerpt"] for hit in reader.search(query, 2)]
        cases.append((key, query, task, notes))
    for level in range(1, 6):
        reports = [(f"text{i}", REPORTS[i][0], None, []) for i in (2*level-2, 2*level-1)]
        for j, (key, query, task, notes) in enumerate(cases + reports):
            for profiled in ((True, False) if (j + level + reverse) % 2 else (False, True)):
                if profiled and schema == 1:
                    reply, cap, hint = V1_PROFILES[level-1]
                    choice = a.select(query, str(level), used=768, reply=reply, level_profile=False)
                    choice.update(level_profile=True, guidance_limit=cap, auto_hint=hint)
                else:
                    choice = a.select(query, str(level), used=768, level_profile=profiled)
                limit = choice["reply_tokens"]
                plan = engine.compose(query, choice, window=OPTIONS["num_ctx"], used=768, reply=limit,
                                      index=index if task else None, passages=notes)
                if plan["level"] != level:
                    raise ValueError("Level changed")
                messages = (bench.messages(task, [], "repair") if task else
                            [dict(role="user", content=query)])
                messages[-1]["content"] += "\n" + plan["guidance"]
                options = dict(OPTIONS, num_predict=limit)
                digest = bench.digest(json.dumps([messages, options], sort_keys=True).encode())
                meta = dict(case=key, level=level, policy="level" if profiled else "shared",
                            prompt=digest, reserve=limit, guidance=plan["cost"], style=bool(plan["register"]))
                yield meta, task, messages, options


def correct(key, task, raw, capped):
    if capped:
        return False
    if not task:
        return bool(re.fullmatch(REPORTS[int(key[4:])][1], raw.strip(), re.S))
    try:
        data = json.loads(raw)
    except ValueError:
        return False
    return (isinstance(data, dict) and set(data) == {"expression"} and type(data["expression"]) is str
            and len(data["expression"]) <= 512 and score(task, data["expression"]) == "pass")


def record(path, model, reverse):
    digest = a.identity(model)
    header = dict(schema=2, model=model, digest=digest, runtime=a.local("version")["version"],
                  reverse=reverse)
    with TemporaryDirectory() as temp, path.open("x", encoding="utf8", newline="\n") as file:
        print(json.dumps(header), file=file, flush=True)
        for meta, task, messages, options in schedule(Path(temp), reverse):
            data, ms = a.generate(model, messages, bench.FORMAT if task else "", options)
            row = dict(meta, answer=data["message"]["content"], capped=data.get("done_reason") != "stop",
                       inputs=data["prompt_eval_count"], outputs=data["eval_count"], ms=ms)
            print(json.dumps(row), file=file, flush=True)
        if a.identity(model) != digest:
            raise ValueError("Model changed")
        print(json.dumps({"complete": True}), file=file)


def verify(path):
    raw = path.read_bytes()
    pins = {ORIGINAL.resolve(): "eefa337a1da0be9d893f092071acebd7fa76ad2c3bcbd8d976145199a899b581",
            DEFAULT.resolve(): "fbd2c7737dc449b7ab788db19c75b88f815b1fccb724dce62604a380d1068062"}
    if path.resolve() in pins and bench.digest(raw) != pins[path.resolve()]:
        raise ValueError("Published profile capture changed")
    lines = iter(raw.decode().splitlines())
    # Both orders use identical per-case prompts. Rebuild once, then swap adjacent pairs.
    expected = None
    results = []
    for line in lines:
        header = json.loads(line)
        if (type(header) is not dict or set(header) != {"schema", "model", "digest", "runtime", "reverse"}
                or type(header["model"]) is not str or type(header["runtime"]) is not str
                or type(header["schema"]) is not int or header["schema"] not in (1, 2)
                or type(header["reverse"]) is not bool
                or type(header["digest"]) is not str or not re.fullmatch(r"[a-f0-9]{64}", header["digest"])):
            raise ValueError("Invalid run header")
        if expected is None:
            schema = header["schema"]
            with TemporaryDirectory() as temp:
                expected = list(schedule(Path(temp), False, schema))
        elif header["schema"] != schema:
            raise ValueError("Keep profile revisions in separate captures")
        totals = {i: {k: Counter() for k in ("shared", "level")} for i in range(1, 6)}
        for offset in range(0, len(expected), 2):
            pair = expected[offset:offset+2]
            passed = {}
            for meta, task, _, options in reversed(pair) if header["reverse"] else pair:
                row = json.loads(next(lines, "null"))
                if (type(row) is not dict or set(row) != set(meta) | {"answer", "capped", "inputs", "outputs", "ms"}
                        or any(row[k] != v or type(row[k]) != type(v) for k, v in meta.items())
                        or type(row["capped"]) is not bool or type(row["answer"]) is not str
                        or len(row["answer"]) > 16384
                        or any(type(row[k]) is not int or row[k] < 0 for k in ("inputs", "outputs", "ms"))
                        or row["outputs"] > options["num_predict"]
                        or row["inputs"] + options["num_predict"] > options["num_ctx"]):
                    raise ValueError(f"Invalid schedule or usage for {meta['case']}")
                counts = totals[row["level"]][row["policy"]]
                ok = correct(row["case"], task, row["answer"], row["capped"])
                kind = "code" if task else "format"
                passed[row["policy"]] = ok
                counts[kind] += int(ok)
                counts[kind + "_outputs"] += row["outputs"]
                counts.update(inputs=row["inputs"], outputs=row["outputs"], capped=int(row["capped"]),
                              calls=1, styled=int(row["style"]))
            if passed["level"] != passed["shared"]:
                winner = "level" if passed["level"] else "shared"
                totals[meta["level"]][winner][kind + "_wins"] += 1
        if json.loads(next(lines, "null")) != {"complete": True}:
            raise ValueError("Incomplete trial")
        results.append(dict(header=header, totals=totals))
    if not results:
        raise ValueError("Empty capture")
    return results


def summary(runs):
    totals = {i: {k: Counter() for k in ("shared", "level")} for i in range(1, 6)}
    for run in runs:
        for level, pair in run["totals"].items():
            for policy, counts in pair.items():
                totals[level][policy].update(counts)
    return dict(totals=totals, runs=runs)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--record", type=Path)
    group.add_argument("--verify", type=Path)
    cli.add_argument("--model")
    cli.add_argument("--reverse", action="store_true")
    flags = cli.parse_args()
    if bool(flags.record) != bool(flags.model) or flags.reverse and not flags.record:
        cli.error("Use --model and optional --reverse only with --record")
    if flags.record:
        record(flags.record, flags.model, flags.reverse)
    print(json.dumps(summary(verify(flags.record or flags.verify or DEFAULT)), sort_keys=True))
