"""Optional local coding trial. Requires an installed Ollama tag and explicit resource limits."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
from time import perf_counter_ns
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "installer/lib"))
from assistance import generate, identity, prepare
from local_batch import Capacity, LocalModel, run_batch
from task_session import Session


def sample(tag, slots, ram, cost, rounds):
    digest = identity(tag)
    opts = SimpleNamespace(window=4096, used=0, reply=None, model=None, assessment=None, level="auto",
                           client="generic", skills=True)
    tasks = [f"Validate this Python expression. Return the integer result of len(range({i}, {i+3}))."
             for i in range(4)]
    registration = LocalModel(tag, (1, 2), cost, 0, slots)
    schema = dict(type="object", properties={"answer": {"type": "integer"}},
                  required=["answer"], additionalProperties=False)

    def infer(model, task, plan):
        data, _ = generate(model, [dict(role="system", content=plan["guidance"]),
                                   dict(role="user", content=task)], schema,
                           dict(num_ctx=4096, num_predict=32, temperature=0, seed=107))
        if data.get("done_reason") != "stop":
            raise ValueError("Incomplete")
        return json.loads(data["message"]["content"])

    def verify(task, reply):
        return reply == {"answer": 3} and type(reply["answer"]) is int

    def trial(n):
        session = Session()
        before = perf_counter_ns()
        rows = run_batch(tasks, [registration], lambda: Capacity(ram, 0, slots),
                         lambda task: prepare(task, opts, session=session), infer, verify, workers=n)
        duration = perf_counter_ns() - before
        return dict(ms=round(duration/1e6, 3), passed=sum(r["status"] == "ok" for r in rows),
                    jobs=[dict(status=r["status"], timing=r["timing"]) for r in rows])

    if cost*slots > ram:
        raise ValueError("Insufficient budget for requested concurrency")
    warmup = trial(1)
    if any(r["status"] not in ("ok", "rejected") for r in warmup["jobs"]):
        raise ValueError("Warm-up incomplete")
    samples = {n: [] for n in (1, slots)}
    for i in range(rounds):
        for n in ((1, slots) if i % 2 == 0 else (slots, 1)):
            samples[n].append(trial(n))
    if digest != identity(tag):
        raise ValueError("Model changed")
    return {n: dict(median_ms=statistics.median(s["ms"] for s in rows),
                    passed=sum(s["passed"] for s in rows), samples=rows) for n, rows in samples.items()}


def repairs(tag, baseline, *, arithmetic=False):
    """Paired fixed tasks with executable truth tables. Never execute generated text."""
    import operator
    from task_latency import CLIENTS

    operations = {"<": operator.lt, ">": operator.gt, "<=": operator.le, ">=": operator.ge,
                  "==": operator.eq, "!=": operator.ne}
    cases = [
        ("Validate the repair of def eligible(age): return age > 18. Age 18 must qualify.",
         [(17, 18, False), (18, 18, True), (19, 18, True)]),
        ("Validate the repair of def has_room(count): return count <= 8. At 8 the buffer is full.",
         [(7, 8, True), (8, 8, False), (9, 8, False)]),
    ]
    schema = dict(type="object", properties={"answer": {"type": "string", "enum": list(operations)}},
                  required=["answer"], additionalProperties=False)
    if arithmetic:
        cases = [(f"Validate this Python expression. Return the integer result of len(range({i}, {i+3})).", 3)
                 for i in range(4)]
        schema["properties"]["answer"] = {"type": "integer"}
    digest = identity(tag)
    output = {}
    for n, client in enumerate(CLIENTS):
        session = Session()
        opts = SimpleNamespace(window=4096, used=0, reply=None, model=None, assessment=None,
                               level="auto", client=client, skills=True)
        prepare("warm up", opts, session=session)
        rows = []
        for i, (question, checks) in enumerate(cases):
            task = question if arithmetic else question + " Return only the replacement comparison operator in answer."
            plans = []
            for kind in (("one", "warm") if (n+i) % 2 else ("warm", "one")):
                start = perf_counter_ns()
                if kind == "one":
                    command = [sys.executable, "-IBS", str(baseline), "--skills", "--client", client]
                    plan = json.loads(subprocess.check_output(command, input=task.encode(), timeout=30))
                else:
                    plan = prepare(task, opts, session=session)
                plans.append(plan)
                ready = perf_counter_ns()
                response, _ = generate(tag, [dict(role="system", content=plan["guidance"]),
                                             dict(role="user", content=task)], schema,
                                       dict(num_ctx=4096, num_predict=32, temperature=0, seed=107))
                end = perf_counter_ns()
                try:
                    answer = json.loads(response["message"]["content"])["answer"]
                    if arithmetic:
                        correct = type(answer) is int and answer == checks
                    else:
                        op = operations[answer]
                        correct = all(op(x, y) is expected for x, y, expected in checks)
                    ok = response.get("done_reason") == "stop" and correct
                except (ValueError, KeyError, TypeError):
                    ok = False
                done = perf_counter_ns()
                rows.append(dict(kind=kind, case=i, passed=ok, plan_ns=ready-start,
                                 generation_ns=end-ready, verification_ns=done-end, total_ns=done-start))
            if plans[0] != plans[1]:
                raise ValueError("Guidance changed")
        output[client] = rows
    if digest != identity(tag):
        raise ValueError("Model changed")
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model", required=True)
    cli.add_argument("--slots", type=int, choices=range(2, 9), required=True)
    cli.add_argument("--ram-mib", type=int, required=True)
    cli.add_argument("--slot-mib", type=int, required=True)
    cli.add_argument("--rounds", type=int, default=4, choices=range(1, 21))
    cli.add_argument("--repairs", type=Path, metavar="BASELINE", help="Also compare a trusted assistance.py on two fixes per client")
    cli.add_argument("--expressions", type=Path, metavar="BASELINE",
                     help="Compare four range lengths per client against a trusted assistance.py")
    args = cli.parse_args()
    report = {"batch": sample(args.model, args.slots, args.ram_mib, args.slot_mib, args.rounds)}
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if args.repairs:
        report["repairs"] = repairs(args.model, args.repairs)
    if args.expressions:
        report["expressions"] = repairs(args.model, args.expressions, arithmetic=True)
    print(json.dumps(report))
