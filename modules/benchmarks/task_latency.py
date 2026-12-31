"""Offline guidance round trips. Use temporary settings and compare every plan."""
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
from time import perf_counter_ns

CLIENTS = ("codex", "claude-code", "hermes", "moa", "pi", "opencode", "cursor", "antigravity", "dsh")
TASKS = ("summarize", "validate inputs", "find callers", "debug a crash", "coordinate modules")
CLI = Path(__file__).resolve().parents[2] / "installer/lib/assistance.py"


def median(values):
    return round(statistics.median(values) / 1e6, 3)


def replay(client, previous, env):
    flags = ["--client", client, "--skills"]
    one = [sys.executable, "-IBS", str(previous), *flags]
    stream = [sys.executable, "-IBS", str(CLI), *flags, "--stream"]
    timings = {"one_shot": [], "new": [], "repeat": []}
    start = perf_counter_ns()
    with subprocess.Popen(stream, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env) as proc:
        def send(task, level):
            proc.stdin.write(json.dumps(dict(task=task, level=level)).encode()+b"\n")
            proc.stdin.flush()
            row = json.loads(proc.stdout.readline())
            if row["status"] != "ok":
                raise ValueError("Invalid guidance")
            return row

        try:
            send("warm up", "auto")
            first = perf_counter_ns() - start
            for kind in ("new", "repeat"):
                for i, task in enumerate(TASKS, 1):
                    for level in ("auto", str(i)):
                        def once():
                            before = perf_counter_ns()
                            raw = subprocess.check_output([*one, "--level", level], input=task.encode(),
                                                          env=env, timeout=30)
                            value = json.loads(raw)
                            timings["one_shot"].append(perf_counter_ns() - before)
                            return value

                        def warm():
                            before = perf_counter_ns()
                            value = send(task, level)
                            timings[kind].append(perf_counter_ns() - before)
                            if value["timing"]["hits"] != int(kind == "repeat"):
                                raise ValueError("Unexpected cache state")
                            return value["plan"]

                        a, b = (once(), warm()) if (i % 2 == 0) == (level == "auto") else (warm(), once())
                        if a != b or a["level"] != i:
                            raise ValueError(f"Plan mismatch for {client} level {level}")
        finally:
            proc.stdin.close()
        if proc.wait(timeout=15):
            raise ValueError("Worker failed")
    return dict(first_ms=round(first/1e6, 3), median_ms={k: median(v) for k, v in timings.items()},
                samples_ns=timings)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--baseline", type=Path, default=CLI, help="Trusted one-shot assistance.py")
    cli.add_argument("--client", choices=CLIENTS)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, STARLOTUS_NO_METRICS="1", STARLOTUS_PACK_SETTINGS=str(Path(tmp)/"packs.json"),
                   STARLOTUS_REPLY_REGISTRY=str(Path(tmp)/"reply.json"))
        print(json.dumps({c: replay(c, args.baseline, env) for c in ([args.client] if args.client else CLIENTS)}))
