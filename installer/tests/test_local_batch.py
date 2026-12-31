from pathlib import Path
import sys
from threading import Barrier

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from installer.lib.local_batch import Capacity, LocalModel, run_batch


CPU = LocalModel("small", (1, 2), 100, 0, slots=2)
GPU = LocalModel("large", (1, 4), 200, 400, expected_ms=50)


def run(tasks, cap, generate, verify=lambda task, answer: task == answer, **options):
    return run_batch(tasks, [CPU, GPU], cap, lambda task: {"level": task},
                     generate, verify, **options)


def test_limits_and_order():
    rows = run([4, 1, 2, 5], lambda: Capacity(200, 399, 2), lambda m, t, p: t, workers=2)
    assert [r["status"] for r in rows] == ["capacity", "ok", "ok", "unqualified"]
    assert rows[1]["model"] == "small"
    assert run([1], lambda: Capacity(200, 400, 1), lambda m, t, p: t)[0]["model"] == "large"
    for row in rows:
        t = row["timing"]
        assert min(t.values()) >= 0 and 2*t["total_ns"] == sum(t.values())


def test_adapt_and_run_concurrently():
    gate = Barrier(2, timeout=5)
    limits = iter([2, 2, 0, 0])

    def call(model, task, plan):
        gate.wait()
        return task

    rows = run([2, 1, 2], lambda: Capacity(200, 0, next(limits)), call, workers=2)
    assert [r["answer"] for r in rows] == [2, 1, None]
    assert rows[2]["status"] == "capacity"


def test_no_retry_or_unverified_answers():
    attempts = []

    def call(model, task, plan):
        attempts.append(task)
        if task == 1:
            raise TimeoutError
        return "draft"

    rows = run([1, 2], lambda: Capacity(200, 0, 2), call, lambda *_: "truthy")
    assert attempts == [1, 2]
    assert [r["status"] for r in rows] == ["generation_error", "rejected"]
    assert all(r["answer"] is None for r in rows)
    with pytest.raises(ValueError):
        run([1], lambda: Capacity(-1, 0, 1), call)
    with pytest.raises(ValueError):
        run([1], lambda: Capacity(200, 0, 1), call, workers=9)
    assert attempts == [1, 2]
