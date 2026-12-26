"""Check the bounded repair trial without an assistant, model or network."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "modules/benchmarks"))
import repair_trial as trial


@pytest.fixture(scope="module")
def schedule():
    return list(trial.schedule(trial.projects()))


def response(target, expression):
    return dict(
        stop="stop",
        inputs=250,
        outputs=30,
        ms=40,
        answer=json.dumps(dict(file=target["file"], function=target["name"], expression=expression)),
    )


def test_blind_schedule_and_positive_controls(schedule):
    assert len(schedule) == 48
    assert sum(len(m["before"]) for m, *_ in schedule[::4]) == 27
    assert sum(m["tests"] for m, *_ in schedule[::4]) == 280
    for i in range(12):
        group = schedule[i * 4 : i * 4 + 4]
        assert [m["arm"] for m, *_ in group] == list(trial.ARMS[i % 4 :] + trial.ARMS[: i % 4])
        assert len({m["case"] for m, *_ in group}) == 1
        for meta, prompt, funcs, base, target in group:
            assert len(funcs) == prompt.count("def ") == 6
            assert prompt.count("# ") == 3
            assert "checks" not in prompt and "reference" not in prompt
            assert meta["prompt"] == trial.digest(prompt)
            if meta["arm"] == "source":
                assert not meta["ids"] and "Given:" not in prompt
            if meta["arm"] == "one":
                assert len(meta["ids"]) <= 1
            for key, status in [("reference", "passed"), ("broken", "failed")]:
                result = trial.grade(funcs, base, target, response(target, target[key]))
                assert result == (status, True, [] if key == "reference" else meta["before"])


def test_hidden_checks_do_not_leak(schedule):
    data = deepcopy(trial.projects())
    data[0]["functions"][0]["checks"].append([100, False])
    assert [p for _, p, *_ in schedule] == [p for _, p, *_ in trial.schedule(data)]


@pytest.mark.parametrize(
    "expr",
    [
        "__import__('os')",
        "subtotal ** 123456",
        "1 << 2",
        "a",
        "True",
        "lambda: 1",
        "subtotal.__class__",
        "10 / 3",
        "1 # ignore",
        "1+" * 33 + "1",
        "0 or subtotal",
        "1_000_001",
        "1000000*1000000*1000000",
    ],
)
def test_unsupported_edits_never_pass(schedule, expr):
    _, _, funcs, base, target = schedule[0]
    assert trial.grade(funcs, base, target, response(target, expr))[0] == "invalid"


def test_false_positive_controls(schedule):
    meta, _, funcs, base, target = schedule[0]
    # Returning the integer 1 cannot satisfy a Boolean test.
    assert trial.grade(funcs, base, target, response(target, "1"))[2] == [
        "delivery.0",
        "delivery.1",
        "delivery.2",
        "delivery.3",
    ]
    bad = response(funcs[1], "0")
    status, located, after = trial.grade(funcs, base, target, bad)
    assert status == "failed" and not located and set(after) - set(meta["before"])
    good = response(target, target["reference"])
    for extra in [dict(ms=120001), dict(stop="length"), dict(inputs=2048)]:
        assert trial.grade(funcs, base, target, {**good, **extra})[0] == "incomplete"
    for answer in ['{"file":"x","file":"x"}', "null", "[]", "not JSON"]:
        assert trial.grade(funcs, base, target, {**good, "answer": answer})[0] == "invalid"


def test_offline_replay_rejects_incomplete_or_mismatched_records(schedule, tmp_path):
    data = trial.projects()
    header = dict(
        model=trial.MODELS[0],
        runtime="test",
        weights="a" * 64,
        options=trial.OPTIONS,
        suite=trial.digest(data),
    )
    records = [{**m, **response(f, f["reference"])} for m, _, _, _, f in schedule]
    path = tmp_path / "run.jsonl"

    def read(rows, start=header):
        path.write_text("\n".join(map(json.dumps, [start] + rows)), encoding="utf8")
        return trial.replay(path, data)

    assert all(len(s["passed"]) == 12 for s in read(records)["scores"].values())
    for bad in [
        records[:-1],
        records + [records[-1]],
        records[::-1],
        [dict(records[0], prompt="0" * 64)] + records[1:],
        [dict(records[0], before=[])] + records[1:],
        [dict(records[0], outputs=81)] + records[1:],
    ]:
        with pytest.raises(ValueError):
            read(bad)
    with pytest.raises(ValueError):
        read(records, dict(header, suite="0" * 64))


def test_published_runs():
    reports = trial.bundled(trial.projects())
    assert [sum(len(r["follow_up"][a]["recovered"]) for r in reports) for a in trial.ARMS] == [2, 6, 7, 6]
    for report, counts in zip(reports, [[0, 0, 0, 0], [0, 3, 1, 2]], strict=True):
        assert report["issues"] == 12
        assert [len(s["passed"]) for s in report["scores"].values()] == counts
        for arm in trial.ARMS:
            assert report["scores"][arm]["unchanged"] == report["follow_up"][arm]["attempts"]


def test_follow_up_only_for_unchanged_edits(schedule):
    data = trial.projects()
    path = trial.HERE / "repair-qwen.jsonl"
    reports = [trial.replay(path, data)]
    rows = []
    for meta, message, funcs, base, target in trial.retry_schedule(data, path, trial.MODELS[0]):
        assert "First proposal:" in message and "checks" not in message
        rows.append({**meta, **response(target, target["reference"])})
    assert len(rows) == 39
    trial.follow_up(data, [path], reports, rows)
    assert sum(len(s["recovered"]) for s in reports[0]["follow_up"].values()) == len(rows)
    for bad in [rows[:-1], rows + rows[:1], [dict(rows[0], previous="a" * 64)] + rows[1:]]:
        with pytest.raises(ValueError):
            trial.follow_up(data, [path], reports, bad)
