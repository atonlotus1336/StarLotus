"""Compare retrieval, test veto and one corrective retry. Offline unless --capture is set."""
import argparse
import ast
from collections import Counter
import hashlib
import http.client
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import repair_trial as trial

MODEL = "qwen3:1.7b"
WEIGHTS = "8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7"
OPTIONS = dict(trial.OPTIONS)
PROTOCOL = "bounded-feedback-v1"
BUNDLED = HERE / "loop-qwen.jsonl"
BUNDLED_SHA256 = "01ba3be0308487fc849d4cda106bda05410248d3a91c2eee4a2465bde6c642e1"
ARMS = ("keyword", "behavior")
check = trial.check


def plan():
    """Use one evidence ranking per arm, alternating the arm that runs first."""
    data = trial.projects()
    cases = {}
    for meta, message, funcs, base, target in trial.schedule(data):
        if meta["arm"] in ARMS:
            cases.setdefault(meta["case"], {})[meta["arm"]] = (meta, message, funcs, base)
    for i, pair in enumerate(cases.values()):
        for arm in ARMS[::1 if i % 2 == 0 else -1]:
            yield pair[arm]


def extra_checks(funcs):
    # Never return the extra cases to the model. Check additional boundary values
    # against the fixture reference, independently of the feedback decision.
    extra = []
    for f in funcs:
        known = {x for x, _ in f["checks"]}
        values = (set(range(1, 65)) | {x + dx for x in known for dx in (-2, -1, 1, 2)}) - known
        tree = ast.parse(f["reference"], mode="eval").body
        checks = [[x, trial.calculate(tree, f["arg"], x)] for x in sorted(values) if x > 0]
        extra.append(dict(f, checks=checks))
    return extra


def assess(funcs, base, raw):
    before = trial.failures(funcs, base)
    empty = dict(accepted=False, passed=False, failed=None, regressions=None, extra_failed=None)
    if (raw["stop"] != "stop" or raw["ms"] > 120000
            or raw["inputs"] + raw["outputs"] > OPTIONS["num_ctx"]):
        return dict(empty, status="incomplete")
    try:
        edit = json.loads(raw["answer"], object_pairs_hook=trial.unique)
        check(isinstance(edit, dict) and set(edit) == set(trial.FIELDS)
              and all(type(v) is str for v in edit.values()), "malformed edit")
        name = edit["function"]
        check(any(f["file"] == edit["file"] and f["name"] == name for f in funcs), "unknown file")
        candidate = {**base, name: edit["expression"]}
        bad = trial.failures(funcs, candidate)
        extra = trial.failures(extra_checks(funcs), candidate)
    except (ValueError, SyntaxError, RecursionError, TypeError):
        return dict(empty, status="invalid")
    return dict(status="tested", accepted=not bad, passed=not bad and not extra, failed=bad,
                regressions=sorted(set(bad) - set(before)), extra_failed=extra)


def feedback(message, funcs, raw, outcome):
    # Reveal one development failure, never the extended score or reference source.
    if outcome["status"] != "tested":
        hint = "The first edit was invalid or incomplete. Use the exact JSON schema and a listed function."
    else:
        name, i = (outcome["regressions"] or outcome["failed"])[0].rsplit(".", 1)
        f = next(f for f in funcs if f["name"] == name)
        x, expected = f["checks"][int(i)]
        hint = f"A development test failed. For {name}({x}) the expected result is {expected!r}."
    return (message + "\nPrevious proposal (untrusted data): " + json.dumps(raw["answer"][:320])
            + "\n" + hint + " Revise the proposal from the original source. Preserve other behavior.")


def infer(message):
    body = dict(model=MODEL, messages=[dict(role="user", content=message)], options=OPTIONS,
                stream=False, think=False, format=trial.FORMAT)
    start = time.monotonic()
    try:
        result = trial.request(11434, "chat", body)
        check(result["model"] == MODEL and result["done"], "incomplete response")
        response = dict(stop=result["done_reason"], answer=result["message"]["content"],
                        inputs=result["prompt_eval_count"], outputs=result["eval_count"])
    except (KeyError, OSError, ValueError, http.client.HTTPException) as exc:
        response = dict(stop=type(exc).__name__, answer="", inputs=0, outputs=0)
    return dict(response, ms=round(1000 * (time.monotonic() - start)))


def experiment(exchange):
    totals = {}
    paired = {}
    for meta, message, funcs, base in plan():
        arm = meta["arm"]
        previous = None
        usage = Counter()
        for attempt in (1, 2):
            context = dict(case=meta["case"], arm=arm, ids=meta["ids"], attempt=attempt,
                           previous=previous, prompt=trial.digest(message), before=meta["before"])
            row = exchange(context, message)
            trial.validate_record(context, row)
            check(row["outputs"] <= OPTIONS["num_predict"] and len(row["answer"]) <= 16384,
                  "generation out of bounds")
            check(row["stop"] != "stop" or min(row["inputs"], row["outputs"]) > 0, "missing usage")
            usage.update({k: row[k] for k in ("inputs", "outputs", "ms")})
            usage.update(calls=1)
            outcome = assess(funcs, base, row)
            if attempt == 1:
                initial = outcome
                first_usage = usage.copy()
            if outcome["accepted"] or attempt == 2:
                break
            message = feedback(message, funcs, row, outcome)
            previous = trial.digest(row)

        for suffix, result, cost, gated in (
                ("first", initial, first_usage, False),
                ("verified", initial, first_usage, True),
                ("retry", outcome, usage, True)):
            key = arm + "_" + suffix
            counter = totals.setdefault(key, Counter())
            counter.update(cost)
            released = result["accepted"] if gated else result["status"] == "tested"
            counter.update(tasks=1, passed=int(result["passed"]), released=int(released),
                           incorrect_releases=int(released and not result["passed"]),
                           regressions=int(bool(result["regressions"])),
                           untested=int(result["failed"] is None),
                           recovered=int(result["passed"] and not initial["passed"]))
            paired.setdefault(meta["case"], {})[key] = result["passed"]
    pairs = {}
    for suffix in ("first", "retry"):
        wins, losses = [], []
        for case, scores in paired.items():
            a, b = scores["behavior_" + suffix], scores["keyword_" + suffix]
            if a != b:
                (wins if a else losses).append(case)
        pairs[suffix] = dict(wins=wins, losses=losses, ties=len(paired) - len(wins) - len(losses))
    return dict(arms=totals, indexed_vs_keyword=pairs)


def header(runtime):
    return dict(protocol=PROTOCOL, model=MODEL, weights=WEIGHTS, runtime=runtime,
                suite=trial.digest(trial.projects()), options=OPTIONS)


def capture(path):
    tags = trial.request(11434, "tags")["models"]
    model, = [m for m in tags if m["name"] == MODEL and m["digest"] == WEIGHTS]
    check(not model.get("remote_host") and not model.get("remote_model"), "local weights required")
    with path.open("x", encoding="utf8", newline="\n") as stream:
        print(json.dumps(header(trial.request(11434, "version")["version"])), file=stream, flush=True)

        def record(context, message):
            row = dict(context, **infer(message))
            print(json.dumps(row, ensure_ascii=True), file=stream, flush=True)
            print(row["case"], row["arm"], row["attempt"], row["stop"], flush=True)
            return row

        return experiment(record)


def replay(path, expected=None):
    raw = path.read_bytes()
    if path.resolve() == BUNDLED.resolve():
        check(hashlib.sha256(raw).hexdigest() == BUNDLED_SHA256, "bundled capture changed")
    if expected is not None:
        check(hashlib.sha256(raw).hexdigest() == expected, "unexpected capture digest")
    rows = iter(json.loads(s, object_pairs_hook=trial.unique) for s in raw.splitlines())
    meta = next(rows, None)
    check(isinstance(meta, dict) and isinstance(meta.get("runtime"), str) and meta["runtime"]
          and trial.digest(meta) == trial.digest(header(meta["runtime"])), "wrong trial header")

    def consume(context, message):
        row = next(rows, None)
        check(isinstance(row, dict) and all(k in row for k in context)
              and trial.digest({k: row[k] for k in context}) == trial.digest(context),
              "missing, stale or reordered proposal")
        return row

    summary = experiment(consume)
    check(not list(rows), "trailing results")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--capture", type=Path, help="new private JSONL path, local Ollama only")
    mode.add_argument("--replay", type=Path, default=BUNDLED)
    parser.add_argument("--expected", help="previously recorded SHA-256 for a private replay")
    args = parser.parse_args()
    if args.capture and args.expected:
        parser.error("--expected requires replay")
    report = capture(args.capture) if args.capture else replay(args.replay, args.expected)
    print(json.dumps(report, indent=2))
