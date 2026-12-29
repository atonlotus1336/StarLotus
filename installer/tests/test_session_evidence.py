"""Use only private disposable counters. Never write to a configured host."""
from contextlib import closing
from pathlib import Path
import sqlite3
from types import SimpleNamespace
import sys
import tempfile

import pytest

before = sys.path.copy()
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules"/"benchmarks"))
import session_evidence as sessions
sys.path[:] = before


@pytest.fixture
def diary(monkeypatch):
    with tempfile.TemporaryDirectory() as temp:
        folder, path = Path(temp)/"activity", Path(temp)/"private.db"
        sessions.activity.enable(folder)
        sessions.diary.init(path)
        monkeypatch.setattr(sessions, "os", SimpleNamespace(environ={}))
        with closing(sessions.diary.connect(path)) as db:
            yield db, folder


def test_join_is_scoped_and_private(diary):
    db, folder = diary
    session = "fixture-session-private"
    def record(host="codex", raw=session, tool="star_search"):
        assert sessions.activity.record(folder, host, tool, True,
                                        environ={sessions.activity.IDS[host]: raw})
    record()
    sessions.start(db, folder, "codex", session, "essentials", "model-private")
    with pytest.raises(sqlite3.IntegrityError):
        sessions.start(db, folder, "codex", session, "essentials", "model-private")
    record("hermes")
    record(raw="")
    record(raw="different")
    record(tool="auto_context")
    record()
    assert sessions.report(db)["codex"]["closed"] == 0
    with pytest.raises(ValueError):
        sessions.finish(db, folder, "codex", session, "passed", "voluntary", -1, "correct")
    sessions.finish(db, folder, "codex", session, "passed", "voluntary", 0, "correct")
    group = sessions.report(db)["codex"]
    assert group["linked"] == 1 and group["remaining"] == 49
    item = group["arms"]["essentials"]
    assert item["calls"] == item["hits"] == 2 and item["automatic_calls"] == 1
    assert item["passed"] == item["voluntary"] == item["checked"] == item["correct"] == 1
    with pytest.raises(ValueError):
        sessions.finish(db, folder, "codex", session, "passed", "voluntary", 0, "correct")
    dump = "\n".join(db.iterdump())
    assert session not in dump and "model-private" not in dump


@pytest.mark.parametrize("flag", ["STARLOTUS_NO_METRICS", "PYTEST_CURRENT_TEST"])
def test_opt_out_and_unlinked(diary, monkeypatch, flag):
    db, folder = diary
    args = db, folder, "hermes", "private"
    monkeypatch.setitem(sessions.os.environ, flag, "yes")
    with pytest.raises(ValueError):
        sessions.start(*args, "keyword", "model")
    monkeypatch.delitem(sessions.os.environ, flag)
    sessions.start(*args, "keyword", "model")
    sessions.finish(*args, "unverified", "unused", 0, "unchecked")
    group = sessions.report(db)["hermes"]
    assert group["without_linked_calls"] == 1 and group["linked"] == 0


def test_revocation_and_rotation(diary):
    db, folder = diary
    args = db, folder, "claude-code", "session"
    sessions.start(*args, "stock", "model")
    (folder/"enabled").unlink()
    with pytest.raises(ValueError):
        sessions.finish(*args, "passed", "unused", 0, "unchecked")
    sessions.activity.enable(folder)
    with pytest.raises(ValueError):
        sessions.finish(*args, "passed", "unused", 0, "unchecked")
    assert sessions.report(db)["claude-code"]["closed"] == 0
