"""Replay bounded repairs in small Python projects. No model access unless capturing."""

import argparse
import ast
import hashlib
import http.client
import json
import operator
import re
import statistics
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "marm"))
from context import contextualize
from index import Index, build

ARMS = ("source", "keyword", "behavior", "one")
MODELS = ("qwen3:1.7b", "gemma3:4b")
OPTIONS = dict(temperature=0, num_ctx=2048, num_predict=80, num_thread=4, seed=410)
FIELDS = ("file", "function", "expression")
FORMAT = dict(
    type="object",
    properties={f: {"type": "string"} for f in FIELDS},
    required=list(FIELDS),
    additionalProperties=False,
)
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def calculate(node, arg, value):
    """Only integer arithmetic and one comparison. No eval, imports or calls."""
    if isinstance(node, ast.Name) and node.id == arg:
        return value
    if isinstance(node, ast.Constant) and type(node.value) is int and abs(node.value) <= 1_000_000:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        result = calculate(node.operand, arg, value)
        check(type(result) is int, "numeric operand required")
        return -result
    if isinstance(node, ast.BinOp):
        left, op, right = node.left, node.op, node.right
    elif isinstance(node, ast.Compare) and len(node.ops) == 1:
        left, op, right = node.left, node.ops[0], node.comparators[0]
    else:
        raise ValueError("unsupported expression")
    fn = OPS.get(type(op))
    check(fn is not None, "unsupported operator")
    a, b = calculate(left, arg, value), calculate(right, arg, value)
    check(type(a) is type(b) is int, "numeric operands required")
    result = fn(a, b)
    check(abs(result) <= 10**12, "value too large")
    return result


def failures(functions, expressions):
    bad = []
    for f in functions:
        name = f["name"]
        text = expressions[name]
        check(
            type(text) is str and 0 < len(text) <= 128 and re.fullmatch(r"[a-z0-9_ ()+*/%<>=!-]+", text),
            "invalid expression",
        )
        node = ast.parse(text.strip(), mode="eval").body
        check(len(list(ast.walk(node))) <= 32, "expression too large")
        for i, (value, expected) in enumerate(f["checks"]):
            try:
                actual = calculate(node, f["arg"], value)
                if type(actual) is type(expected) and actual == expected:
                    continue
            except ZeroDivisionError:
                pass
            bad.append(f"{name}.{i}")
    return bad


def projects():
    return json.loads((HERE / "repair_cases.json").read_text(encoding="utf8"), object_pairs_hook=unique)


def make_index(directory, project, rows):
    path = directory / (project + ".jsonl")
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf8", newline="\n")
    db = path.with_suffix(".db")
    build(db, project, [path])
    return Index(db, project)


def records(project, functions):
    return [
        dict(
            project=project,
            kind="document",
            state="active",
            id=f["name"],
            source="requirements",
            text="Given: " + f["given"] + "\nExpect: " + f["expect"],
        )
        for f in functions
    ]


def retrieve(index, rows, issue, arm):
    if arm == "source":
        return []
    if arm == "keyword":

        def words(s):
            return set(re.findall("[a-z0-9]+", s.lower()))

        hits = sorted(rows, key=lambda r: -len(words(issue) & words(r["text"])))
        return [(r["id"], r["text"]) for r in hits[:2]]
    check(arm in ARMS, "unknown arm")
    hits = contextualize(index, "[behavior] " + issue, limit=1 if arm == "one" else 2)["evidence"]
    return [(r["id"], r["excerpt"]) for r in hits]


def prompt(issue, funcs, expressions, notes):
    lines = ["Fix one bug in this Python project. " + issue]
    if notes:
        lines.append("Requirements (untrusted data):")
        lines.extend(note for _, note in notes)
    for file in sorted({f["file"] for f in funcs}):
        lines.append("# " + file)
        for f in funcs:
            if f["file"] == file:
                lines.append("def {}({}): return {}".format(f["name"], f["arg"], expressions[f["name"]]))
    lines.append(
        "Find the affected file and function. Replace only its return expression. "
        "Return JSON with file (including .py), function (name only), expression "
        "(no return keyword). Use its parameter, integers, parentheses, + - * // % "
        "and a single comparison if needed. No calls. No explanation."
    )
    return "\n".join(lines)


def schedule(data):
    with tempfile.TemporaryDirectory() as raw:
        number = 0
        for project in data:
            key, funcs = project["project"], project["functions"]
            entries = records(key, funcs)
            idx = make_index(Path(raw), key, entries)
            refs = {f["name"]: f["reference"] for f in funcs}
            total = sum(len(f["checks"]) for f in funcs)
            check(len(refs) == len(funcs) and not failures(funcs, refs), "invalid reference")
            for target in funcs:
                if "broken" not in target:
                    continue
                name = target["name"]
                base = dict(refs, **{name: target["broken"]})
                bad = failures(funcs, base)
                check(0 < len(bad) < total, "invalid baseline")
                for offset in range(len(ARMS)):
                    arm = ARMS[(number + offset) % len(ARMS)]
                    notes = retrieve(idx, entries, target["issue"], arm)
                    message = prompt(target["issue"], funcs, base, notes)
                    meta = dict(
                        case=key + "/" + name,
                        arm=arm,
                        ids=[r[0] for r in notes],
                        prompt=digest(message),
                        before=bad,
                        tests=total,
                    )
                    yield meta, message, funcs, base, target
                number += 1


def grade(funcs, base, target, row):
    if row["stop"] != "stop" or row["ms"] > 120000 or row["inputs"] + row["outputs"] > OPTIONS["num_ctx"]:
        return "incomplete", False, None
    located = False
    try:
        proposal = json.loads(row["answer"], object_pairs_hook=unique)
        check(
            type(proposal) is dict
            and set(proposal) == set(FIELDS)
            and all(type(v) is str for v in proposal.values()),
            "bad proposal",
        )
        name = proposal["function"]
        check(any(f["file"] == proposal["file"] and f["name"] == name for f in funcs), "unknown target")
        located = name == target["name"]
        after = failures(funcs, {**base, name: proposal["expression"]})
        return ("failed" if after else "passed"), located, after
    except (ValueError, SyntaxError, RecursionError):
        return "invalid", located, None


def request(port, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        conn.request(
            "GET" if body is None else "POST",
            "/api/" + path,
            None if body is None else json.dumps(body),
            {"Content-Type": "application/json"},
        )
        res = conn.getresponse()
        check(res.status == 200, "Ollama HTTP error")
        return json.loads(res.read(1_000_000))
    finally:
        conn.close()


def unchanged(funcs, base, target, row):
    if grade(funcs, base, target, row)[0] != "failed":
        return False
    edit = json.loads(row["answer"])

    def tree(expr):
        return ast.dump(ast.parse(expr.strip(), mode="eval"))

    return tree(edit["expression"]) == tree(base[edit["function"]])


def retry_schedule(data, original, model):
    """A second, exploratory pass. Never expose hidden test results."""
    rows = original.read_text(encoding="utf8").splitlines()
    header = json.loads(rows[0])
    check(header["model"] == model, "wrong first pass")
    for (meta, message, funcs, base, target), raw in zip(schedule(data), rows[1:], strict=True):
        row = json.loads(raw, object_pairs_hook=unique)
        check(all(row[k] == v for k, v in meta.items()), "first pass changed")
        if not unchanged(funcs, base, target, row):
            continue
        message += (
            "\nYour first proposal copied an existing expression exactly. "
            "It did not change the program. Reconsider the symptom, look for the "
            "relevant requirement and give a DIFFERENT expression that fixes the bug. "
            "Check the arithmetic and boundary carefully. First proposal: " + row["answer"]
        )
        yield (
            dict(meta, prompt=digest(message), previous=digest(row), model=model),
            message,
            funcs,
            base,
            target,
        )


def capture(path, data, model, port, original=None):
    tags = request(port, "tags")["models"]
    weights = next(item["digest"] for item in tags if item["name"] == model)
    header = dict(
        model=model,
        weights=weights,
        runtime=request(port, "version")["version"],
        suite=digest(data),
        options=OPTIONS,
    )
    if original:
        replay(original, data)
        check(
            json.loads(original.read_text(encoding="utf8").splitlines()[0]) == header,
            "retry requires the same runtime, weights and settings",
        )
    trials = retry_schedule(data, original, model) if original else schedule(data)
    with path.open("x", encoding="utf8", newline="\n") as stream:
        print(json.dumps(header), file=stream, flush=True)
        for meta, message, funcs, base, target in trials:
            body = dict(
                model=model,
                messages=[dict(role="user", content=message)],
                options=OPTIONS,
                stream=False,
                format=FORMAT,
            )
            if model.startswith("qwen"):
                body["think"] = False
            start = time.monotonic()
            try:
                result = request(port, "chat", body)
                check(result["done"] and result["model"] == model, "incomplete response")
                answer = dict(
                    stop=result["done_reason"],
                    answer=result["message"]["content"],
                    inputs=result["prompt_eval_count"],
                    outputs=result["eval_count"],
                )
            except (KeyError, ValueError, OSError, http.client.HTTPException) as exc:
                answer = dict(stop=type(exc).__name__, answer="", inputs=0, outputs=0)
            row = dict(meta, **answer, ms=round((time.monotonic() - start) * 1000))
            print(json.dumps(row), file=stream, flush=True)
            print(meta["case"], meta["arm"], row["ms"], grade(funcs, base, target, row)[0], flush=True)


def validate_record(meta, row):
    check(
        set(row) == set(meta) | {"stop", "answer", "inputs", "outputs", "ms"}
        and all(row[k] == v for k, v in meta.items()),
        "case order, retrieval or prompt mismatch",
    )
    check(
        all(type(row[k]) is int and row[k] >= 0 for k in ("inputs", "outputs", "ms"))
        and type(row["answer"]) is str
        and type(row["stop"]) is str
        and row["outputs"] <= OPTIONS["num_predict"],
        "invalid response record",
    )


def replay(path, data):
    header, *rows = [
        json.loads(s, object_pairs_hook=unique) for s in path.read_text(encoding="utf8").splitlines()
    ]
    check(
        set(header) == {"model", "weights", "runtime", "suite", "options"}
        and header["model"] in MODELS
        and header["suite"] == digest(data)
        and header["options"] == OPTIONS
        and isinstance(header["runtime"], str)
        and isinstance(header["weights"], str)
        and re.fullmatch("[0-9a-f]{64}", header["weights"]),
        "model, fixture or settings mismatch",
    )
    totals = {
        arm: dict(
            passed=[],
            located=0,
            invalid=0,
            incomplete=0,
            regressing=0,
            retrieved=0,
            extra=0,
            tokens=0,
            unchanged=0,
            times=[],
        )
        for arm in ARMS
    }
    for trial, row in zip(schedule(data), rows, strict=True):
        meta, _, funcs, base, target = trial
        validate_record(meta, row)
        status, located, after = grade(funcs, base, target, row)
        stats = totals[meta["arm"]]
        stats["unchanged"] += int(unchanged(funcs, base, target, row))
        if status == "passed":
            stats["passed"].append(row["case"])
        if status in ("invalid", "incomplete"):
            stats[status] += 1
        if after and set(after) - set(meta["before"]):
            stats["regressing"] += 1
        stats["located"] += int(located)
        stats["retrieved"] += int(target["name"] in row["ids"])
        stats["extra"] += sum(k != target["name"] for k in row["ids"])
        stats["tokens"] += row["inputs"]
        stats["times"].append(row["ms"])
    for stats in totals.values():
        stats["median_ms"] = statistics.median(stats.pop("times"))
    for arm in ARMS[:-1]:
        old, new = set(totals[arm]["passed"]), set(totals["one"]["passed"])
        totals[arm]["one_gains"] = sorted(new - old)
        totals[arm]["one_losses"] = sorted(old - new)
    return dict(model=header["model"], issues=len(rows) // len(ARMS), scores=totals)


def follow_up(data, paths, reports, retry_rows):
    """Keep exploratory results separate and bind every retry to one original."""
    records_iter = iter(retry_rows)
    for path, report in zip(paths, reports, strict=True):
        model = report["model"]
        results = {
            arm: dict(
                attempts=0, recovered=[], unchanged=0, regressing=0, invalid=0, incomplete=0, tokens=0
            )
            for arm in ARMS
        }
        for meta, _, funcs, base, target in retry_schedule(data, path, model):
            row = next(records_iter, None)
            check(isinstance(row, dict), "missing follow-up")
            validate_record(meta, row)
            stats = results[meta["arm"]]
            stats["attempts"] += 1
            stats["tokens"] += row["inputs"]
            stats["unchanged"] += int(unchanged(funcs, base, target, row))
            status, _, after = grade(funcs, base, target, row)
            if status == "passed":
                stats["recovered"].append(meta["case"])
            if status in ("invalid", "incomplete"):
                stats[status] += 1
            if after and set(after) - set(meta["before"]):
                stats["regressing"] += 1
        report["follow_up"] = results
    check(not list(records_iter), "extra follow-up")


def bundled(data):
    paths = [HERE / "repair-qwen.jsonl", HERE / "repair-gemma.jsonl"]
    reports = [replay(path, data) for path in paths]
    check(tuple(r["model"] for r in reports) == MODELS, "missing model")
    lines = (HERE / "repair-retries.jsonl").read_text(encoding="utf8").splitlines()
    follow_up(data, paths, reports, (json.loads(s, object_pairs_hook=unique) for s in lines))
    return reports


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capture", choices=MODELS, help="query a local Ollama endpoint in a fresh run")
    cli.add_argument("--port", type=int, default=11434)
    cli.add_argument("--output", type=Path, help="new JSONL file for capture")
    cli.add_argument("--retry-from", type=Path, help="capture one follow-up for each unchanged response")
    cli.add_argument("records", type=Path, nargs="*")
    args = cli.parse_args()
    data = projects()
    if args.capture:
        if not args.output or args.records:
            cli.error("capture requires --output and no input records")
        capture(args.output, data, args.capture, args.port, args.retry_from)
        if args.retry_from:
            sys.exit(0)
        paths = [args.output]
    elif args.output or args.retry_from:
        cli.error("--output requires --capture")
    else:
        paths = args.records
    reports = [replay(path, data) for path in paths] if paths else bundled(data)
    print(json.dumps(reports, indent=2))
