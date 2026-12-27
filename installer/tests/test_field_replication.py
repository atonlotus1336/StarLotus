import importlib.util
import json
from pathlib import Path
import sqlite3
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sessions = load("modules/benchmarks/field_sessions.py")
kit = load("tools/replication-kit.py")


def test_ordinary_denominator_and_privacy(tmp_path, monkeypatch):
    path = tmp_path / "local.db"
    with pytest.raises(ValueError):
        sessions.connect(path)
    sessions.init(path)
    with pytest.raises(FileExistsError):
        sessions.init(path)
    db = sessions.connect(path)
    try:
        monkeypatch.setattr(sessions.time, "time", lambda: 100)
        for kind, key, normal in (("ordinary", "my-session", True), ("demo", "not-real", True),
                                  ("ordinary", "private-session", False), ("scripted", "script", True),
                                  ("ordinary", "pending", True)):
            sessions.start(db, key, "hermes", "essentials", kind, "my-local-model", normal)
        with pytest.raises(sqlite3.IntegrityError):
            sessions.start(db, "my-session", "hermes", "keyword", "ordinary", "other", True)
        monkeypatch.setattr(sessions.time, "time", lambda: 142)
        with pytest.raises(ValueError):
            sessions.finish(db, "my-session", "hermes", "passed", "voluntary", 43, "correct")
        for key in ("my-session", "not-real", "private-session", "script"):
            sessions.finish(db, key, "hermes", "passed", "voluntary", 8, "correct")
        with pytest.raises(ValueError):
            sessions.finish(db, "my-session", "hermes", "failed", "unused", 0, "unchecked")
        report = sessions.report(db)["hosts"]
        host = report["hermes"]
        assert (host["closed"], host["remaining"], host["open"], host["excluded"]) == (1, 49, 1, 3)
        bucket, = host["arms"]["essentials"].values()
        assert (bucket["elapsed_seconds"], bucket["review_seconds"], bucket["voluntary_rate"]) == (42, 8, 1)
        assert report["codex"]["remaining"] == 50
    finally:
        db.close()
    for secret in (b"my-session", b"my-local-model", b"private-session"):
        assert secret not in path.read_bytes() and secret not in json.dumps(report).encode()


def test_failed_sessions_do_not_disappear(tmp_path):
    path = tmp_path / "demo.db"
    sessions.init(path)
    db = sessions.connect(path)
    try:
        for i in range(50):
            sessions.start(db, str(i), "pi", "stock", "ordinary", "demo", True)
            sessions.finish(db, str(i), "pi", "abandoned", "unavailable", 0, "unchecked")
        h = sessions.report(db)["hosts"]["pi"]
        bucket, = h["arms"]["stock"].values()
        assert h["remaining"] == 0 and bucket["outcomes"]["abandoned"] == 50
        assert bucket["voluntary_rate"] is None
    finally:
        db.close()


def test_ordinary_review_kit_reproducible_and_tamper_evident(tmp_path):
    archive = tmp_path / "test.zip"
    info = kit.build(archive)
    assert info == kit.build(tmp_path / "copy.zip")
    with pytest.raises(FileExistsError):
        kit.build(archive)
    with zipfile.ZipFile(archive) as package:
        assert all(name.startswith("StarLotus/") and ".." not in name.split("/") for name in package.namelist())
        package.extractall(tmp_path)
    root = tmp_path / "StarLotus"
    result = kit.run_checks(root)
    assert kit.audit(result)["independence_verified"] is False
    result["checks"][1]["result"]["arms"]["keyword_first"]["passed"] += 1
    with pytest.raises(ValueError):
        kit.audit(result)
    (root / "modules/benchmarks/repair_cases.json").write_text("[]", encoding="utf8")
    with pytest.raises(ValueError):
        kit.run_checks(root)
