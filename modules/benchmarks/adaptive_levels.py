"""Local task guidance pilot. Replaying saved responses never calls a model."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench
from installer.lib import assistance
from tasks import TASKS, score

ARMS = ("search", "1", "2", "3", "4", "5", "auto")
OPTIONS = dict(num_ctx=4096, num_predict=96, seed=211, temperature=0)
DEFAULT = bench.ROOT / "docs/ADAPTIVE-TRIAL.jsonl"


def trials(limit):
    with TemporaryDirectory() as folder:
        service = bench.setup(Path(folder))
        for i, task in enumerate(TASKS):
            ids = bench.select("starlotus", task[1], service)
            for arm in ARMS[i % len(ARMS):] + ARMS[:i % len(ARMS)]:
                messages = bench.messages(task, ids, "implement")
                level = 0
                if arm != "search":
                    choice = assistance.select(task[1], arm, ceiling=limit, window=OPTIONS["num_ctx"],
                                               used=512, reply=OPTIONS["num_predict"], level_profile=False)
                    level = choice["level"]
                    messages[0]["content"] = choice["guidance"] + "\n\n" + messages[0]["content"]
                fingerprint = bench.digest(json.dumps(messages, sort_keys=True).encode())
                yield task, arm, level, messages, fingerprint


def record(path, model):
    if path.exists():
        raise ValueError("Choose a new result file")
    probe = assistance.assess(model)
    header = dict(version=1, probe=probe, options=OPTIONS, runtime=assistance.local("version")["version"])
    with path.open("x", encoding="utf8", newline="\n") as handle:
        print(json.dumps(header), file=handle, flush=True)
        for task, arm, level, messages, key in trials(probe["ceiling"]):
            reply, ms = assistance.generate(model, messages, bench.FORMAT, OPTIONS)
            try:
                value = json.loads(reply["message"]["content"])
                text = value["expression"]
                if set(value) != {"expression"} or type(text) is not str or reply.get("done_reason") != "stop":
                    text = ""
            except (ValueError, KeyError, TypeError):
                text = ""
            row = [task[0], arm, level, key, text, reply["prompt_eval_count"], reply["eval_count"],
                   ms, score(task, text)]
            print(json.dumps(row), file=handle, flush=True)
    if assistance.identity(model) != probe["digest"]:
        raise ValueError("Model changed during run. Discard this run.")


def verify(path):
    text = path.read_text(encoding="utf-8")
    if path.resolve() == DEFAULT.resolve() and bench.digest(text.encode()) != (
            "2e9d7915ddab1e3dc59aa2a057d4fce5cffa4fb5dc29de90233210fce7bc5aac"):
        raise ValueError("Published trial changed")
    lines = iter(text.splitlines())
    results = []
    for line in lines:
        header = json.loads(line)
        probe = header["probe"]
        if (header["version"] != 1 or header["options"] != OPTIONS
                or assistance.ceiling(probe["checks"]) != probe["ceiling"]
                or not isinstance(probe["digest"], str) or len(probe["digest"]) != 64
                or len(probe["elapsed_ms"]) != 5 or any(type(n) is not int or n < 0 for n in probe["elapsed_ms"])
                or len(probe["truncated"]) != 5 or any(type(b) is not bool for b in probe["truncated"])
                or any(ok and capped for ok, capped in zip(probe["checks"], probe["truncated"]))):
            raise ValueError("Invalid trial settings")
        totals = {arm: Counter() for arm in ARMS}
        for task, arm, level, _, key in trials(probe["ceiling"]):
            row = json.loads(next(lines, "null"))
            if (type(row) is not list or len(row) != 9 or row[:4] != [task[0], arm, level, key]
                    or type(row[4]) is not str or row[-1] != score(task, row[4])
                    or any(type(x) is not int or x < 0 for x in row[5:8])):
                raise ValueError("Missing or inconsistent task, guidance, score or usage")
            totals[arm].update({row[-1]: 1, "inputs": row[5], "outputs": row[6], "ms": row[7]})
        results.append(dict(model=probe["model"], ceiling=probe["ceiling"], arms=totals))
    if not results:
        raise ValueError("Empty trial")
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group()
    source.add_argument("--record", type=Path)
    source.add_argument("--verify", type=Path, default=DEFAULT)
    cli.add_argument("--model")
    args = cli.parse_args()
    if bool(args.record) != bool(args.model):
        cli.error("Recording requires --record FILE --model LOCAL_TAG")
    if args.record:
        record(args.record, args.model)
    print(json.dumps(verify(args.record or args.verify), indent=2))
