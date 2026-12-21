"""Exercise provider handoffs with isolated test doubles. No worker activation."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer import parts

SCRIPT = "modules/execution-providers/providers.py"
spec = importlib.util.spec_from_file_location("execution_providers", ROOT / SCRIPT)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


class Host:
    def __init__(self):
        self.state = dict(installed=True, reachable=True, admitted=True, enabled=True,
                          harness="editor", runtime="linux", identity="v1")
        self.offers = []
        self.trials = []
        self.changed = {}
        self.response = None

    def inspect(self):
        return self.state.copy()

    def trial(self, q):
        self.trials.append(q)
        if q["provider"] == "prime":
            r = dict(accepted=q["allowed"], refused=["outside.txt"], workers_started=0)
        elif q["provider"] == "omp":
            r = dict(replacements={f: s.replace("draft", "ready") for f, s in q["files"].items()},
                     applied=False)
        elif q["provider"] == "orca":
            r = dict(outputs={k: v[::-1] for k, v in q["inputs"].items()},
                     workers={"left": "first", "right": "second"})
        else:
            r = dict(findings=[dict(file=next(iter(q["files"])), line=1, issue="over_limit")])
        r["challenge"] = q["challenge"]
        r.update(self.changed)
        return r

    def submit(self, offer):
        self.offers.append(offer)
        if self.response == "timeout":
            raise TimeoutError
        if self.response is not None:
            return self.response
        return dict(state="accepted", job=offer["job"], handle="receipt")


@pytest.fixture
def setup():
    now = [100]
    pool = api.Providers("editor", "linux", clock=lambda: now[0], ttl=30)
    hosts = {k: Host() for k in api.ROLES}
    for k, h in hosts.items():
        pool.bind(k, inspect=h.inspect, trial=h.trial, submit=h.submit)
    return pool, hosts, now


def allow(offer):
    return True


@pytest.mark.parametrize("name,lane", [("omp", "T2"), ("prime", "T3"), ("orca", "T4"), ("herdr", "S2")])
def test_role_specific_task_and_one_offer(setup, name, lane):
    pool, hosts, now = setup
    assert pool.status(name)["reachable"] and not pool.status(name)["qualified"]
    assert not pool.qualify(name)["qualified"] and not hosts[name].trials
    assert pool.dispatch("j", lane, name, authorize=allow, independent=True)["result"] == "blocked"
    assert pool.qualify(name, approved=True)["eligible"]
    assert pool.dispatch("j", lane, name, authorize=allow, independent=True)["result"] == "accepted"
    assert pool.dispatch("j", lane, name, authorize=allow, independent=True)["result"] == "hold"
    assert len(hosts[name].offers) == 1
    now[0] += 30
    assert pool.status(name)["reason"] == "expired"
    assert not pool.status(name)["qualified"]


@pytest.mark.parametrize("name,changed", [
    ("prime", {"workers_started": 1}), ("prime", {"refused": []}),
    ("omp", {"applied": True}), ("omp", {"applied": 0}), ("omp", {"replacements": {}}),
    ("orca", {"workers": {"left": "one", "right": "One"}}), ("orca", {"outputs": {}}),
    ("herdr", {"verdict": "pass"}), ("herdr", {"findings": []}),
    ("herdr", {"challenge": "old"}),
])
def test_failed_retest_revokes_prior_pass(setup, name, changed):
    pool, hosts, _ = setup
    assert pool.qualify(name, approved=True)["eligible"]
    hosts[name].changed = changed
    assert pool.qualify(name, approved=True)["reason"] == "trial_failed"
    assert not pool.status(name)["eligible"]


@pytest.mark.parametrize("field,value,reason", [
    ("runtime", "other", "wrong_scope"), ("harness", "other", "wrong_scope"),
    ("reachable", False, "unreachable"), ("installed", False, "not_installed"),
    ("identity", "v2", "changed"), ("enabled", False, "disabled"),
    ("admitted", False, "host_blocked"),
])
def test_invalidation(setup, field, value, reason):
    pool, hosts, _ = setup
    pool.qualify("omp", approved=True)
    hosts["omp"].state[field] = value
    status = pool.status("omp")
    assert status["reason"] == reason and not status["eligible"]


def batch(pool, **options):
    return pool.dispatch("j", "T3", "orca", serial=True, independent=True, **options)


@pytest.mark.parametrize("reply", [
    "timeout", {}, {"state": "unknown"}, {"state": "refused", "job": "j", "started": 0},
    {"state": "refused", "job": "wrong", "started": False},
    {"state": "refused", "job": "j", "started": False, "workers": ["live"]},
    {"state": "partial", "started": True}, {"state": "accepted", "job": "j"},
])
def test_uncertain_start_holds_even_on_retry(setup, reply):
    pool, hosts, _ = setup
    for k in ("orca", "omp"):
        pool.qualify(k, approved=True)
    hosts["orca"].response = reply
    assert batch(pool, authorize=allow)["result"] == "hold"
    assert batch(pool, authorize=allow)["result"] == "hold"
    assert len(hosts["orca"].offers) == 1 and not hosts["omp"].offers


def test_fallback_requires_separate_approval(setup):
    pool, hosts, _ = setup
    for k in ("orca", "omp"):
        pool.qualify(k, approved=True)
    hosts["orca"].response = dict(state="refused", started=False, job="j")
    approvals = []

    def decide(offer):
        approvals.append(offer["provider"])
        return offer["provider"] == "orca"

    assert batch(pool, authorize=decide)["result"] == "blocked"
    assert approvals == ["orca", "omp"] and not hosts["omp"].offers


def test_no_bypass_on_denial_or_scope_change(setup):
    pool, hosts, _ = setup
    pool.qualify("orca", approved=True)
    pool.qualify("omp", approved=True)
    assert batch(pool, authorize=lambda _: False)["result"] == "blocked"
    assert not hosts["orca"].offers and not hosts["omp"].offers

    def changed(offer):
        hosts["omp"].state["identity"] = "v2"
        return True

    assert pool.dispatch("other", "T2", "omp", authorize=changed)["result"] == "blocked"
    assert not hosts["omp"].offers


def test_role_separation_and_no_independent_flag(setup):
    pool, hosts, _ = setup
    for k in hosts:
        pool.qualify(k, approved=True)
    for provider, lane in [("herdr", "T3"), ("orca", "T2"), ("prime", "T1"), ("omp", "S2")]:
        assert pool.dispatch("x", lane, provider, authorize=allow)["result"] == "blocked"
    assert pool.dispatch("x", "T4", "orca", authorize=allow)["result"] == "blocked"
    assert not any(h.offers for h in hosts.values())


def test_native_gate_and_host_policy(setup):
    pool, hosts, _ = setup
    host = hosts["prime"]
    host.state["diagnostic"] = dict(prime_mcp="CONNECTED", session_tools="STALE")
    api.connect(pool, "prime", host)
    assert not pool.qualify("prime", approved=True)["eligible"]
    host.state["diagnostic"]["session_tools"] = "VISIBLE"
    assert pool.status("prime")["eligible"]
    host.state["admitted"] = False
    assert not pool.status("prime")["eligible"]
    pool.unbind("prime")
    assert pool.status("prime")["reason"] == "unbound"


def test_native_diagnostics_not_global_status():
    row = dict(harness="editor", state="ACTIVE", runtime="READY", switch="full",
               qualification="production", qualification_reason="VALID")
    d = dict(result="READY", orca=dict(rows=[row]))
    assert api.native_check("orca", d, "editor")
    assert not api.native_check("orca", d, "other")
    row["qualification_reason"] = "NOT_REQUIRED"
    assert not api.native_check("orca", d, "editor")
    row["state"] = "BLOCKED"
    assert not api.native_check("orca", d, "editor")
    assert not api.native_check("omp", {"verdict": "READY"}, "editor")
    assert not api.native_check("herdr", {"status": "READY"}, "editor")


@pytest.mark.parametrize("mode", ["watch", "off"])
def test_inactive_modes_have_no_effects(mode):
    def unexpected(*args):
        pytest.fail("inactive callback")
    pool = api.Providers("editor", "linux", mode=mode)
    pool.bind("herdr", inspect=unexpected, trial=unexpected, submit=unexpected)
    assert pool.qualify("herdr", approved=True)["reason"] == mode
    assert pool.dispatch("j", "S1", "herdr", authorize=unexpected)["result"] == mode


def test_extracted_pack(tmp_path):
    cat = parts.catalog()
    files = parts.assemble(ROOT, cat, parts.select(cat, ["execution-providers"]))
    archive = tmp_path / "pack.zip"
    archive.write_bytes(parts.archive(files))
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts"
    assert "execution-providers [auto]" in (folder / "STARLOTUS.md").read_text(encoding="utf8")
    cmd = [sys.executable, "-I", "-B", str(folder / SCRIPT)]
    subprocess.run(cmd + ["--self-test"], check=True, cwd=folder)
    refused = json.loads(subprocess.check_output(cmd + ["--demo", "refused"], cwd=folder))
    assert refused["submitted"] == ["orca", "omp"] and refused["simulation"]
    assert refused["outcome"]["provider"] == "omp"
    report = tmp_path / "probe.json"
    report.write_text('{"prime_mcp":"CONNECTED","session_tools":"VISIBLE"}')
    status = json.loads(subprocess.check_output(cmd + ["--report", "prime", "--file", str(report),
                                                      "--harness", "editor"], cwd=folder))
    assert status["diagnostic_passed"] and not status["eligible"] and not status["qualified"]
