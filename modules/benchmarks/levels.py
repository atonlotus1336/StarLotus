"""Compare real generic guidance blocks. Network use is opt-in and loopback only."""
import argparse
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bench
from installer import integrate, parts
from tasks import TASKS, score

ARMS = ("plain", "keyword", "search", "L1", "L2", "L3", "L4", "L5", "Full")
OPTIONS = dict(bench.OPTIONS, seed=211, num_ctx=4096)
HEADER = {"schema": 1, "model": bench.MODEL, "options": OPTIONS}


def blocks(folder):
    text = (bench.ROOT / "docs/LOCAL-MODELS.md").read_text(encoding="utf8")
    catalog = parts.catalog()
    levels = [re.findall(r"--part ([\w-]+)", line) for line in text.splitlines()
              if "installer/integrate.py" in line and "--harness generic --part " in line]
    levels.append([p["id"] for p in catalog["parts"] if p["pack_files"]])
    if list(map(len, levels)) != [3, 5, 7, 9, 11, 37]:
        raise ValueError("recipe sizes changed")
    with patch.dict(os.environ, STARLOTUS_PACK_SETTINGS=str(folder / "empty.json")):
        return {arm: integrate.block(parts.select(catalog, sorted(ids)), ["generic"], {})[0]
                for arm, ids in zip(ARMS[3:], levels, strict=True)}


def prompts(folder):
    guidance = blocks(folder)
    service = bench.setup(folder)
    for offset, task in enumerate(TASKS):
        keywords = bench.select("keyword", task[1], service)
        indexed = bench.select("starlotus", task[1], service)
        for arm in ARMS[offset:] + ARMS[:offset]:
            ids = [] if arm == "plain" else keywords if arm == "keyword" else indexed
            prompt = bench.messages(task, ids, "implement")
            if arm in guidance:
                prompt[0]["content"] = guidance[arm] + "\n\n" + prompt[0]["content"]
            key = bench.digest(json.dumps(prompt, sort_keys=True).encode())
            yield task, arm, prompt, key


def sample(prompt):
    data = bench.request("chat", dict(model=bench.MODEL, messages=prompt, think=False,
                                      stream=False, format=bench.FORMAT, options=OPTIONS))
    if not data.get("done") or data.get("model") != bench.MODEL:
        raise ValueError("missing model response")
    try:
        obj = json.loads(data["message"]["content"])
        value = obj["expression"]
        if data.get("done_reason") != "stop" or not isinstance(value, str) or set(obj) != {"expression"}:
            value = ""
    except (KeyError, ValueError, TypeError):
        value = ""
    return [value, data["prompt_eval_count"], data["eval_count"]]


def capture(path):
    model = next(m for m in bench.request("tags")["models"] if m["name"] == bench.MODEL)
    if model.get("remote_host") or model.get("remote_model"):
        raise ValueError("use a locally installed model")
    header = dict(HEADER, digest=model["digest"], runtime=bench.request("version")["version"])
    with path.open("x", encoding="utf8", newline="\n") as out, TemporaryDirectory() as raw:
        print(json.dumps(header), file=out)
        for task, arm, prompt, key in prompts(Path(raw)):
            answer = sample(prompt)
            row = [task[0], arm, key, *answer, score(task, answer[0])]
            print(json.dumps(row), file=out, flush=True)
            print(task[0], arm, row[-1], flush=True)


def evaluate(rows, trials):
    totals = {arm: [0, 0, 0, 0] for arm in ARMS}
    for row, (task, arm, _, key) in zip(rows, trials, strict=True):
        name, label, fingerprint, answer, inputs, outputs, outcome = row
        if (name, label, fingerprint) != (task[0], arm, key) or score(task, answer) != outcome:
            raise ValueError("trial identity, prompt or score changed")
        if not isinstance(answer, str) or any(type(v) is not int or v < 0 for v in (inputs, outputs)):
            raise ValueError("invalid recorded response")
        for i, v in enumerate((outcome == "pass", outcome == "invalid", inputs, outputs)):
            totals[arm][i] += v
    return totals


def verify(path):
    raw = path.read_text(encoding="utf8")
    if path.suffix == ".md":
        raw = raw.split("```jsonl\n", 1)[1].split("```", 1)[0]
    header, *rows = map(json.loads, raw.splitlines())
    if (any(header.get(k) != v for k, v in HEADER.items())
            or not re.fullmatch("[a-f0-9]{64}", header["digest"]) or not header["runtime"]):
        raise ValueError("experiment header changed")
    with TemporaryDirectory() as tmp:
        return evaluate(rows, prompts(Path(tmp)))


def selftest():
    with TemporaryDirectory() as tmp:
        trials = list(prompts(Path(tmp)))
    rows = [[t[0], a, k, t[4], 1, 1, "pass"] for t, a, _, k in trials]
    if not all(v[0] == len(TASKS) for v in evaluate(rows, trials).values()):
        raise AssertionError("reference answer")
    for bad in (rows[:-1], rows[::-1], [rows[0][:-1] + ["wrong"], *rows[1:]]):
        try:
            evaluate(bad, trials)
        except ValueError:
            continue
        raise AssertionError("accepted missing, reordered or altered result")
    print("PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--selftest", action="store_true")
    actions.add_argument("--record", type=Path)
    actions.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.selftest:
        selftest()
    elif args.record:
        capture(args.record)
    else:
        print(json.dumps(verify(args.verify), indent=2))
