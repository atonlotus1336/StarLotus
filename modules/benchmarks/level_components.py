"""Paired local component pilot. Run without arguments to replay the public capture."""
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
import bench
from installer.lib import assistance as a, level_runtime as engine
from index import Index, build
from tasks import score
import workspace

CASES = HERE / "level_cases.json"
DEFAULT = bench.ROOT / "docs/LEVEL-COMPONENTS.jsonl"
OPTIONS = dict(num_ctx=4096, num_predict=96, temperature=0, seed=317)
ARMS = {
    "stock": (), "keyword": (), "indexed": (), "budget": ("budget",),
    "communication": ("communication",), "skills": ("skills",),
    "calibrated": ("skills", "calibration"), "source": ("retrieval",),
    "validation": (), "retry": (), "feedback": (), "combined": tuple(sorted(engine.COMPONENTS)),
}


def corpus(folder):
    rows = json.loads(CASES.read_text(encoding="utf8"))
    source = folder / "source"
    source.mkdir()
    names, notes = [], {}
    for key, _, args, wrong, _, _, _, rule in rows:
        names.append(key + ".py")
        notes[key] = key + ": " + rule
        (source / names[-1]).write_text(
            f'def {key}({", ".join(args.split())}):\n    """{rule}"""\n    return {wrong}\n',
            encoding="utf8", newline="\n")
    data = folder / "rules.jsonl"
    data.write_text("".join(json.dumps(dict(project="Pilot", kind="document", source=k, id=k,
                                             state="active", text=v))+"\n" for k, v in notes.items()),
                    encoding="utf8", newline="\n")
    db = folder / "rules.db"
    build(db, "Pilot", [data])
    code = folder / "code.db", "Pilot", source
    workspace.refresh(*code, names)
    return rows, notes, Index(db, "Pilot"), code


def schedule(folder, checks):
    rows, notes, reader, code = corpus(folder)
    capabilities = dict(zip(engine.CAPABILITIES, checks, strict=True))
    arms = list(ARMS)
    for i, (key, query, args, broken, reference, axes, example, _) in enumerate(rows):
        task = (key, query, args, broken, reference, list(product(*axes)))
        visible = (*task[:-1], [tuple(example)])
        if (score(task, reference) != "pass" or score(visible, broken) != "wrong"
                or tuple(example) not in task[-1] or len(task[-1]) < 2):
            raise ValueError("Invalid test controls")
        request = bench.messages(task, [], "repair")
        choice = a.select(query, reply=OPTIONS["num_predict"], level_profile=False)
        if choice["level"] != 1+i//2:
            raise ValueError(f"Unexpected level for {key}")
        hits = [hit["excerpt"] for hit in reader.search(query, 2)]
        terms = set(re.findall(r"\w+", query.lower()))
        keyword = sorted(notes.values(), key=lambda s: -len(terms & set(re.findall(r"\w+", s.lower()))))[:2]
        for arm in arms[i:] + arms[:i]:
            selected = [] if arm == "stock" else keyword if arm == "keyword" else hits
            # Simulate two host sources returning the same first passage.
            passages = selected + selected[:1]
            result = engine.compose(query, choice, window=OPTIONS["num_ctx"], used=768,
                                    reply=OPTIONS["num_predict"], capabilities=capabilities,
                                    index=code, components=ARMS[arm], passages=passages)
            messages = [dict(m) for m in request]
            messages[1]["content"] += "\n" + result["guidance"]
            yield arm, task, visible, result["level"], messages


def trial(arm, task, visible, level, messages, call):
    attempts = []

    def propose(reason):
        prompt = list(messages)
        if reason:
            prompt += [dict(role="assistant", content=json.dumps({"expression": attempts[-1]["answer"]})),
                       dict(role="user", content="Try once more. " + ("" if arm == "retry" else reason))]
        key = bench.digest(json.dumps(prompt, sort_keys=True).encode())
        item = call(key, prompt)
        if (type(item) is not dict or set(item) != {"prompt", "answer", "inputs", "outputs", "ms", "capped"}
                or item["prompt"] != key or type(item["answer"]) is not str
                or len(item["answer"]) > 512 or type(item["capped"]) is not bool
                or item["capped"] and item["answer"]
                or any(type(item[k]) is not int or item[k] < 0 for k in ("inputs", "outputs", "ms"))):
            raise ValueError("Invalid prompt, response or usage")
        attempts.append(item)
        return item["answer"]

    def validate(answer):
        if arm not in ("validation", "retry", "feedback", "combined"):
            return True
        status = score(visible, answer)
        if status == "pass":
            return True
        if status == "invalid":
            return "Use the allowed expression syntax with only the given variables."
        return f"Your expression failed for {task[2]} = {visible[-1][0]}. Check the contract."

    result = engine.attempt(propose, validate, retry=arm in ("retry", "feedback", "combined"))
    return dict(case=task[0], level=level, arm=arm, attempts=attempts,
                outcome=score(task, result["proposal"]) if result["proposal"] is not None else "withheld",
                first=score(task, attempts[0]["answer"]))


def record(path, model):
    if path.exists():
        raise ValueError("Use a fresh output path")
    report = a.assess(model)
    header = dict(schema=1, model=report, runtime=a.local("version")["version"],
                  options=OPTIONS, corpus=bench.digest(CASES.read_bytes()))

    def call(key, prompt):
        data, ms = a.generate(model, prompt, bench.FORMAT, OPTIONS)
        capped = data.get("done_reason") != "stop"
        try:
            raw = json.loads(data["message"]["content"])
            value = raw["expression"]
            if set(raw) != {"expression"} or type(value) is not str or len(value) > 512 or capped:
                value = ""
        except (KeyError, TypeError, ValueError):
            value = ""
        return dict(prompt=key, answer=value, inputs=data["prompt_eval_count"],
                    outputs=data["eval_count"], ms=ms, capped=capped)

    with TemporaryDirectory() as temp, path.open("x", encoding="utf8", newline="\n") as file:
        print(json.dumps(header), file=file, flush=True)
        for args in schedule(Path(temp), report["checks"]):
            print(json.dumps(trial(*args, call)), file=file, flush=True)
        if a.identity(model) != report["digest"]:
            raise ValueError("Model changed during trial")
        print(json.dumps({"complete": True}), file=file)


def verify(path):
    raw = path.read_bytes()
    if path.resolve() == DEFAULT.resolve() and bench.digest(raw) != "d3cdbf2e3e227d09401f876dd8991cd1893bdc73da6fa40e580c9de910d2704d":
        raise ValueError("Published capture changed")
    lines = iter(raw.decode().splitlines())
    results = []
    for line in lines:
        header = json.loads(line)
        probe = header["model"]
        if (header["schema"] != 1 or header["options"] != OPTIONS
                or header["corpus"] != bench.digest(CASES.read_bytes())
                or not re.fullmatch(r"[a-f0-9]{64}", probe["digest"])
                or len(probe["elapsed_ms"]) != 5
                or any(type(n) is not int or n < 0 for n in probe["elapsed_ms"])
                or a.ceiling(probe["checks"]) != probe["ceiling"]
                or any(type(t) is not bool or (t and ok)
                       for t, ok in zip(probe["truncated"], probe["checks"], strict=True))):
            raise ValueError("Invalid model or trial controls")
        totals = {k: Counter() for k in ARMS}
        # Apply the visible gate to the exact same indexed replies to isolate withholding.
        gate = Counter()
        with TemporaryDirectory() as temp:
            for args in schedule(Path(temp), probe["checks"]):
                row = json.loads(next(lines, "null"))
                if type(row) is not dict or type(row.get("attempts")) is not list:
                    raise ValueError("Missing row")
                answers = iter(row["attempts"])
                actual = trial(*args, lambda key, prompt: next(answers, None))
                if row != actual:
                    raise ValueError("Inconsistent schedule or score")
                if args[0] == "indexed":
                    answer = actual["attempts"][0]["answer"]
                    accepted = score(args[2], answer) == "pass"
                    gate["accepted" if accepted else "withheld"] += 1
                    gate["accepted_wrong"] += int(accepted and actual["outcome"] != "pass")
                    gate["correct"] += int(accepted and actual["outcome"] == "pass")
                counts = totals[args[0]]
                counts.update([row["outcome"]])
                for answer in row["attempts"]:
                    counts.update(inputs=answer["inputs"], outputs=answer["outputs"], calls=1,
                                  capped=int(answer["capped"]))
        if json.loads(next(lines, "null")) != {"complete": True}:
            raise ValueError("Incomplete trial")
        results.append(dict(model=probe["model"], checks=probe["checks"], totals=totals, gate=gate))
    if not results:
        raise ValueError("Empty capture")
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--record", type=Path)
    group.add_argument("--verify", type=Path)
    cli.add_argument("--model")
    flags = cli.parse_args()
    if bool(flags.record) != bool(flags.model):
        cli.error("Pair --record with --model")
    if flags.record:
        record(flags.record, flags.model)
    print(json.dumps(verify(flags.record or flags.verify or DEFAULT), sort_keys=True))
