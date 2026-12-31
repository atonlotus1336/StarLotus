"""Optional subprocess benchmark of eight ASCII cues, independent of the product."""
import sys


def level(line):
    if " coordinate " in line or " migration " in line:
        return "5"
    if " debug " in line or " review " in line:
        return "4"
    if " find " in line or " search " in line:
        return "3"
    if " validate " in line or " test " in line:
        return "2"
    return "1"


def cases(n):
    examples = [
        ("answer now", "1"), ("validate integers", "2"), ("test equality", "2"),
        ("find callers", "3"), ("search index", "3"), ("debug failures", "4"),
        ("review API", "4"), ("coordinate work", "5"), ("migration plan", "5"),
        ("test search debug coordinate", "5"), ("contest finder", "1"),
        ("validate and review", "4"), ("search and test", "3"),
    ]
    rows = [examples[i % len(examples)] for i in range(n)]
    return ("".join(f" {task} item {i} \n" for i, (task, _) in enumerate(rows)).encode(),
            "".join(x[1] for x in rows).encode())


def compare(blood, rust, rounds=9):
    import statistics
    import subprocess
    import time

    programs = [("python", [sys.executable, "-IBS", __file__, "--worker"]),
                ("blood", [str(blood.resolve())]), ("rust", [str(rust.resolve())])]
    output = {}
    for n in (1, 256, 100000):
        data, expected = cases(n)
        samples = {name: [] for name, _ in programs}
        for i in range(-1, rounds):
            offset = i % 3
            for name, cmd in programs[offset:] + programs[:offset]:
                start = time.perf_counter_ns()
                result = subprocess.run(cmd, input=data, capture_output=True, timeout=30, check=True)
                elapsed = time.perf_counter_ns() - start
                if result.stdout != expected:
                    raise ValueError(f"{name} output mismatch for {n} tasks")
                if i >= 0:
                    samples[name].append(elapsed)
        output[n] = {name: dict(median_ms=round(statistics.median(ns)/1e6, 3), ns=ns)
                     for name, ns in samples.items()}
    return output


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        sys.stdout.write("".join(map(level, sys.stdin.read().splitlines())))
    else:
        import argparse
        import json
        from pathlib import Path

        cli = argparse.ArgumentParser(description=__doc__)
        cli.add_argument("blood", type=Path)
        cli.add_argument("rust", type=Path)
        args = cli.parse_args()
        print(json.dumps(compare(args.blood, args.rust)))
