"""Synthetic, opt-in diary tests. Never consult the calling host's identity."""
from contextlib import closing
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

import pytest

original = sys.path[:]
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"modules/benchmarks"))
import session_evidence as field
sys.path[:] = original


@pytest.fixture
def private(monkeypatch):
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        field.activity.enable(folder)
        field.diary.init(folder/"diary")
        monkeypatch.setattr(field, "os", SimpleNamespace(environ={}, name=os.name))
        with closing(field.diary.connect(folder/"diary")) as db:
            yield db, folder


def test_optional_setup_reporting(private):
    db, folder = private
    with pytest.raises(ValueError):
        field.start(db, folder, "codex", "bad", "essentials", "m", level="3")
    for name, attrs in [("legacy", {}), ("base", dict(setup="essentials")),
                        ("pilot", dict(setup="advanced", level="auto"))]:
        field.start(db, folder, "codex", name, "essentials", "m", **attrs)
        field.finish(db, folder, "codex", name, "passed", "requested", 0, "unchecked", rework=0)
    row = field.report(db)["codex"]["arms"]["essentials"]
    assert row["sessions"] == 3
    assert row["by_setup"]["essentials"]["none"]["sessions"] == 1
    assert row["by_setup"]["advanced"]["auto"]["measured"] == 1
    assert "legacy" not in str(row)


@pytest.mark.parametrize("host", field.HOSTS)
def test_each_enrolled_host(private, host):
    db, folder = private
    env = {"STARLOTUS_SESSION_ID":"stable-id"}
    sid = field.activity.session_id(host, env)
    field.start(db, folder, host, sid, "essentials", "model-x")
    field.activity.record(folder, host, "auto_context", True, environ=env)
    field.finish(db, folder, host, sid, "passed", "automatic", 0, "correct",
                 impact="changed", rework=0)
    item = field.report(db)[host]["arms"]["essentials"]
    assert item["changed_with_hit"] == item["automatic_calls"] == 1
    assert item["corrections_measured"] == 1 and item["voluntary_rate"] == 0
    assert "stable-id" not in "".join(db.iterdump())


def test_invalid_close_leaves_observation_open(private):
    db, folder = private
    args = db, folder, "pi", "example"
    field.start(*args, "essentials", "model")
    with pytest.raises(ValueError):
        field.finish(*args, "passed", "unused", 0, "unchecked", impact="changed")
    with pytest.raises(ValueError):
        field.finish(*args, "passed", "voluntary", 0, "correct", rework=999999)
    assert db.execute("SELECT elapsed,calls FROM sessions JOIN observations USING(id)").fetchone() == (None,None)
    field.finish(*args, "unverified", "voluntary", 0, "unchecked")
    row = field.report(db)["pi"]["arms"]["essentials"]
    assert row["voluntary"] == 1 and row["voluntary_with_direct_call"] == 0
    assert row["assessed"] == row["corrections_measured"] == 0


def test_native_id_and_comparable_arms(private):
    db, folder = private
    env = {"STARLOTUS_SESSION_ID":"other", "CODEX_THREAD_ID":"native"}
    assert field.activity.session_id("codex", env) == "native"
    for arm in field.diary.ARMS:
        args = db, folder, "codex", arm
        field.start(*args, arm, "one model")
        field.finish(*args, "failed", "unused", 0, "unchecked")
    assert field.report(db)["codex"]["models_with_all_arms"] == 1


def test_audit_separates_raw_calls_and_outcomes(private):
    db, folder = private
    diary = folder / "diary"
    assert set(field.HOSTS) == set(field.activity.HOSTS)
    empty = field.audit(diary, folder)
    assert empty["counter_enabled"] and not (folder / "daily.sqlite").exists()
    assert all(not any(group.values()) for group in empty["hosts"].values())
    field.activity.record(folder, "codex", "star_search", True, environ={})
    field.diary.start(db, "script", "codex", "stock", "scripted", "sample-m", True)
    field.start(db, folder, "pi", "open-id", "stock", "sample-m")
    field.start(db, folder, "workspace", "private-id", "keyword", "sample-m")
    field.activity.record(folder, "workspace", "star_search", True,
                          environ={"HERMES_SESSION_ID": "private-id"})
    field.finish(db, folder, "workspace", "private-id", "passed", "voluntary", 0, "correct",
                 impact="changed")
    field.start(db, folder, "hermes", "other-id", "keyword", "sample-m")
    field.finish(db, folder, "hermes", "other-id", "passed", "unused", 0, "unchecked")
    files = [diary, folder / "daily.sqlite"]
    before = [p.read_bytes() for p in files]
    report = field.audit(diary, folder)["hosts"]
    assert before == [p.read_bytes() for p in files]
    assert report["codex"]["unlinked_calls"] == 1
    assert report["codex"]["enrolled"] == report["codex"]["linked"] == 0
    assert report["pi"]["enrolled"] == 1 and report["pi"]["closed"] == 0
    assert report["hermes"]["closed"] == 1 and report["hermes"]["linked"] == 0
    assert report["workspace"] == dict(enrolled=1, closed=1, linked=1, calls=1,
                                      unlinked_calls=0, with_hit=1, changed_with_hit=1)
    assert "private-id" not in str(report) and "sample-m" not in str(report)
