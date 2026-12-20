"""Public client checks. All state, examples and fake runtimes are private to a test."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
MINER = ROOT / "modules/recipe-miner/recipe-miner.py"
READER = ROOT / "hooks/memory-digest.py"
DOCTOR = ROOT / "modules/additive-parallel/scripts/orca-control.py"


def invoke(script, *args, extra=None):
    return subprocess.run([sys.executable, "-B", str(script), *map(str, args)],
                          env={**os.environ, **(extra or {})}, input="", capture_output=True,
                          timeout=25, text=True)


def transcript(path, number):
    blocks = [{"type": "tool_use", "name": "Bash",
               "input": {"command": f"orchard {number} {step}"}} for step in range(4)]
    path.write_text(json.dumps({"message": {"content": blocks}}), encoding="utf-8")
    return path


def test_concurrent_same_theme_and_repeated_session(tmp_path):
    stage = tmp_path / "candidates"
    env = dict(os.environ, SKILL_STAGING=str(stage), SKILLS_STORE=str(tmp_path / "approved"))
    files = [transcript(tmp_path / str(i), i) for i in range(4)]
    jobs = [subprocess.Popen([sys.executable, "-B", str(MINER), str(path)],
                             env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE) for path in files + files[:2]]
    exits = []
    for job in jobs:
        job.communicate(timeout=25)
        exits.append(job.returncode)
    assert not any(exits)
    ledger = json.loads((stage / "_mined-ledger.json").read_text())
    assert len(ledger) == len(list(stage.glob("*/CANDIDATE.md"))) == 4
    for key, value in ledger.items():
        assert key in (stage / value["slug"] / "CANDIDATE.md").read_text(encoding="utf-8")
    assert not (tmp_path / "approved").exists()


@pytest.mark.parametrize("bad", [b'{"broken"', b'{}{}', b'[]', b'{"key":null}', b'\xff'])
def test_invalid_history_survives(tmp_path, bad):
    ledger = tmp_path / "_mined-ledger.json"
    ledger.write_bytes(bad)
    result = invoke(MINER, transcript(tmp_path / "example", 1),
                    extra={"SKILL_STAGING": str(tmp_path)})
    assert result.returncode and ledger.read_bytes() == bad
    assert not list(tmp_path.glob("*/CANDIDATE.md"))


def test_interrupted_replace_preserves_rejections(tmp_path, monkeypatch):
    monkeypatch.setenv("SKILL_STAGING", str(tmp_path))
    save = runpy.run_path(str(MINER))["save_ledger"]
    ledger = tmp_path / "_mined-ledger.json"
    ledger.write_bytes(b'{"one":{"status":"rejected"}}')
    def fail(*args):
        raise PermissionError
    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", fail)
        with pytest.raises(PermissionError):
            save({"two": {}})
    assert ledger.read_bytes() == b'{"one":{"status":"rejected"}}'
    assert not list(tmp_path.glob(".mined-*"))


def test_refresh_is_opt_in_and_skips_fresh_snapshots(tmp_path):
    hook = tmp_path / "hooks" / READER.name
    hook.parent.mkdir()
    shutil.copyfile(READER, hook)
    lib = tmp_path / "system/memoryweaver"
    lib.mkdir(parents=True)
    (lib / "__init__.py").touch()
    (lib / "digest.py").write_text(
        "import os,json\nfrom pathlib import Path\n"
        "def write_recent_digest(n):\n"
        "    store = Path(os.environ['MEMORYWEAVER_DATA_DIR'])\n"
        "    (store/'called').touch()\n"
        "    (store/'recent-digest.json').write_text(json.dumps({'stubs':[{'gist':'new'}]}))\n")
    store = tmp_path / "sample store"
    store.mkdir()
    snapshot = store / "recent-digest.json"
    called = store / "called"
    env = {"MEMORYWEAVER_DATA_DIR": str(store), "STARLOTUS_DIGEST_REFRESH_SECONDS": "0"}
    assert not invoke(hook, extra=env).stdout and not called.exists()
    env["STARLOTUS_DIGEST_REFRESH_SECONDS"] = "3600"
    assert "new" in invoke(hook, extra=env).stdout and called.exists()
    called.unlink()
    assert "new" in invoke(hook, extra=env).stdout and not called.exists()
    os.utime(snapshot, (1, 1))
    assert "new" in invoke(hook, extra=env).stdout and called.exists()
    os.utime(snapshot, (1, 1))
    old = snapshot.read_bytes()
    (lib / "digest.py").write_text("raise RuntimeError('unavailable')\n")
    failure = invoke(hook, extra=env)
    assert failure.returncode == 0 and not failure.stdout and not failure.stderr
    assert snapshot.read_bytes() == old


def test_store_error_does_not_clear_snapshot(tmp_path):
    script = """import sys
sys.path.insert(0,sys.argv[1])
from memoryweaver.digest import write_recent_digest, DIGEST_PATH
class Unavailable:
    def query_browse(self, **kw):
        raise OSError()
DIGEST_PATH.write_bytes(b'previous')
result = write_recent_digest(Unavailable())
assert result['error'] and DIGEST_PATH.read_bytes() == b'previous'
"""
    subprocess.run([sys.executable, "-B", "-c", script, str(ROOT / "system")],
                   env=dict(os.environ, MEMORYWEAVER_DATA_DIR=str(tmp_path)), check=True)


def test_offline_diagnosis_does_not_grant_access(tmp_path):
    proof = tmp_path / "qualification.json"
    evidence = tmp_path / "trial.json"
    evidence.write_text(json.dumps(dict(kind="real-coding-ab", harness="codex",
                                        qualified=True, model="sample", route_sha256="a"*64)))
    row = dict(harness="codex", status="qualified", execution_machine="local",
               qualified_at="2025-01-01T00:00:00Z", validity="until_material_change",
               automatic_dispatch_authorized=True, adapter_launch="terminal",
               route_sha256="a"*64, qualification_contract_sha256="b"*64,
               adapter_sha256="c"*64, orca_executable_sha256="d"*64,
               evidence_sha256=hashlib.sha256(evidence.read_bytes()).hexdigest(),
               sample_count=2, max_parallel=2, quality_regressions=0, native_successes=2,
               orca_successes=2, wall_time_ratio=1.2)
    def check(expected, *args):
        result = invoke(DOCTOR, "doctor", "--json", "--harness", "codex",
                        "--qualification", proof, *args,
                        extra={"STARLOTUS_ORCA_EXECUTION_MACHINE": "local"})
        report = json.loads(result.stdout)
        assert result.returncode == 2 and report["status"] == "BLOCKED"
        assert not report["signature_verified"] and not report["changed"]
        assert report["rows"][0]["reason"] == expected

    check("MISSING")
    proof.write_text("invalid")
    check("UNREADABLE")
    def write(**fields):
        proof.write_text(json.dumps(dict(provider="orca", schema_version="1.1",
                                         authority_hmac_sha256="0"*64,
                                         records={"codex": dict(row, **fields)})))
    write(execution_machine="other")
    check("HOST_MISMATCH")
    write(quality_regressions=1)
    check("RECORD_INVALID")
    write()
    check("ROUTE_MISMATCH", "--route-sha256", "e"*64)
    check("CONTRACT_MISMATCH", "--contract-sha256", "e"*64)
    check("MODEL_MISMATCH", "--evidence", evidence, "--model", "different")
    check("HOST_CHECK_REQUIRED", "--evidence", evidence)
    write(wall_time_ratio=0.8)
    check("SLOWER")
    evidence.write_text("{}")
    check("EVIDENCE_MISMATCH", "--evidence", evidence)
    assert invoke(DOCTOR, "on", "--offline", "--harness", "codex").returncode != 0
