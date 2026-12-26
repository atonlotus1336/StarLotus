"""Check the published comparison independently of any model, provider or model server."""
import ast
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "modules" / module) for module in
                ("benchmarks", "execution-efficiency", "worker-transport", "marm", "orchestration-core")]
sys.path.insert(0, str(ROOT))
from bench import HERE, ARMS, TASKS, QUESTIONS, messages, replay, schedule, score, setup, summarize
from tasks import evaluate
from efficiency import plan
from index import Index, build
from worker_port.usage import report
from starlotus_core.local import SessionMemory


def test_balanced_and_no_answer_leak():
    for task in TASKS:
        assert score(task, task[3]) == "wrong"
        assert score(task, task[4]) == "pass"
        for mode in ("repair", "implement"):
            prompt = messages(task, [task[0]], mode)
            assert task[4] not in prompt[1]["content"]
            assert ("Broken expression:" in prompt[1]["content"]) == (mode == "repair")
        order = [a for t, _, a in schedule() if t == task]
        assert all(set(order[i::3]) == set(ARMS) for i in range(3))


@pytest.mark.parametrize("answer", ["__import__('os')", "claimed.attr", "claimed ** 10000",
                                    "claimed if True else 0", "bad", "0 or open('example')",
                                    "True or open('example')", "0"*513, "claimed && returned"])
def test_reject_untrusted_expressions(answer):
    assert score(TASKS[0], answer) == "invalid"


def test_replay_both_studies():
    result = replay(HERE / "results.json")
    assert set(result) == {"repair", "implement"}
    for mode in result:
        assert all(result[mode][a]["total"] == 24 for a in ARMS)
    assert [result["repair"][a]["passed"] for a in ARMS] == [1, 0, 1]
    assert [result["implement"][a]["passed"] for a in ARMS] == [0, 7, 6]


def test_first_action_evidence(tmp_path):
    recorded = json.loads((HERE / "hosts.json").read_bytes())
    assert recorded["digest"] == json.loads((HERE / "results.json").read_bytes())["repair"]["digest"]
    db = tmp_path / "project.db"
    build(db, "Fern", [ROOT / "modules/marm/example.json"])
    index = Index(db, "Fern")
    for row, (prompt, target) in zip(recorded["rows"], QUESTIONS, strict=True):
        assert (row["prompt"], row["expected"]) == (prompt, target)
        if row["calls"]:
            assert row["calls"] == 1 and target
            assert row["hits"] == [hit["id"] for hit in index.search(row["query"])]
            assert target in row["hits"]
        else:
            assert row["query"] is None and row["hits"] == []
    assert sum(r["calls"] for r in recorded["rows"]) == 1
    assert sum(r["stop"] == "length" for r in recorded["rows"]) == 2


def test_damaged_receipt(tmp_path):
    service = setup(tmp_path)
    for changes in [{"outcome": "pass"}, {"notes": []}, {"prompt_sha256": "0"*64},
                    {"input_tokens": -1}, {"wall_ns": 0}, {"arm": "keyword"}]:
        receipt = json.loads((HERE / "results.json").read_bytes())["repair"]
        receipt["rows"][0].update(changes)
        with pytest.raises(ValueError):
            summarize(receipt, service)
    receipt["rows"] = []
    with pytest.raises(ValueError):
        summarize(receipt, service)


def examples(key):
    task, = [t for t in TASKS if t[0] == key]
    tree = ast.parse(task[4], mode="eval").body
    for row in task[5]:
        yield row, evaluate(tree, dict(zip(task[2].split(), row)))


def test_budget_matches_real_planner():
    for (window, required, reply, size), expected in examples("budget"):
        request = dict(window=window, reply=reply, items=[
            dict(id="a", required=True, priority=0, tokens=required),
            dict(id="b", required=False, priority=1, tokens=size)])
        try:
            accepted = "b" in plan(request)["include"]
        except ValueError:
            accepted = False
        assert accepted == expected


def test_bounds_match_project_index(tmp_path):
    setup(tmp_path)
    index = Index(tmp_path / "example.db", "Sample")
    for (length, words, limit), expected in examples("query"):
        query = " ".join(map(str, range(words)))
        if len(query) > length:
            continue  # No such string for this word construction.
        try:
            index.search(query.ljust(length), limit=limit)
            accepted = True
        except ValueError:
            accepted = False
        assert accepted == expected
    for (length, steps), expected in examples("path"):
        try:
            index.path_to("a"*length, ["uses"]*steps)
            accepted = True
        except ValueError:
            accepted = False
        assert accepted == expected


def test_ledger_matches_worker_reporting(tmp_path):
    path = tmp_path / "ledger.db"
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
        CREATE TABLE starlotus_local_v1(id);
        INSERT INTO starlotus_local_v1 VALUES(1);
        CREATE TABLE jobs(job_id);
        INSERT INTO jobs VALUES('sample');
        CREATE TABLE local_events(job_id,kind,payload);
        CREATE TABLE local_grants(job_id,claimed);
        """)
        def observe(events, grants=0):
            with db:
                db.execute("DELETE FROM local_events")
                db.execute("DELETE FROM local_grants")
                db.executemany("INSERT INTO local_events VALUES ('sample',?,?)", events)
                db.executemany("INSERT INTO local_grants VALUES ('sample',0)", [()] * grants)
            return report(path, "sample")

        for (claimed, returned, failed), expected in examples("calls"):
            events = ([("claimed", "{}")] * claimed + [("handler_returned", "{}")] * returned
                      + [("handler_failed", "{}")] * failed)
            assert observe(events)["unresolved_calls"] == expected
        for (calls, runs, failed, errors, timeouts, grants), expected in examples("review"):
            events = [("claimed", "{}")] * (calls + failed) + [("handler_failed", "{}")] * failed
            events += [("worker_started", "{}")] * (runs + errors + timeouts)
            for flag, outcome in [(errors, "error"), (timeouts, "timeout")]:
                if flag:
                    events.append(("worker_run", json.dumps(dict(elapsed_ms=1, outcome=outcome))))
            assert observe(events, grants)["needs_review"] is expected


def test_session_batch_boundaries():
    for (count, size), expected in examples("batch"):
        if size < 2*count:
            continue  # Cannot encode this many JSON objects in that space.
        rows = [{} for _ in range(count)]
        if count:
            rows[0] = {"body": "x" * (size - 2*(count-1) - len(json.dumps({"body": ""})))}
        store = SessionMemory()
        try:
            assert sum(len(json.dumps(row)) for row in rows) == size
            store.write("sample", "decision", rows)
            accepted = True
        except ValueError:
            accepted = False
        finally:
            store.db.close()
        assert accepted == expected
