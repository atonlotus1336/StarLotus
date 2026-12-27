"""Offline contract tests for the optional host controls."""
import importlib.util
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parents[2] / "modules/execution-providers"


def load(name, folder=MODULE):
    spec = importlib.util.spec_from_file_location(name, folder / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


api = load("providers")
Grants = load("owner").Grants
OFFER = dict(harness="editor", runtime="local", provider="omp", identity="sample",
             lane="T3", role="patch")


def pool(*controls):
    p = api.Providers("editor", "local", controls=controls)
    sent = []

    def submit(offer):
        sent.append(offer)
        return dict(state="accepted", job=offer["job"], handle="example")

    def trial(q):
        return dict(challenge=q["challenge"], applied=False,
                    replacements={k: "state=ready\n" for k in q["files"]})

    p.bind("omp", inspect=lambda: dict(harness="editor", runtime="local", identity="sample",
           installed=True, reachable=True, enabled=True, admitted=True), trial=trial, submit=submit)
    assert p.qualify("omp", approved=True)["eligible"]
    return p, sent


def decide(grants, allow):
    grants.decide(OFFER, grant=allow, confirmed=True)
    return True


def test_revocation_during_authorization(tmp_path):
    path = tmp_path / "grants.db"
    owner, reader = Grants(path), Grants(path)
    assert not reader.allows(OFFER) and not path.exists()
    with pytest.raises(ValueError):
        owner.decide(OFFER, grant=True)
    decide(owner, True)
    p, sent = pool(reader.allows)
    assert p.dispatch("first", "T3", "omp", authorize=lambda _: True)["result"] == "accepted"
    result = p.dispatch("next", "T3", "omp", authorize=lambda _: decide(owner, False))
    assert result["reason"] == "control_denied" and len(sent) == 1
    assert not Grants(path).allows(OFFER)


@pytest.mark.parametrize("field", list(OFFER))
def test_no_inherited_scope(tmp_path, field):
    grants = Grants(tmp_path / "grants.db")
    decide(grants, True)
    assert not grants.allows({**OFFER, field: "other"})
    with pytest.raises(ValueError):
        grants.decide({**OFFER, field: "*"}, grant=True, confirmed=True)


@pytest.mark.parametrize("control", [lambda _: 1, lambda _: 1 / 0])
def test_failed_control_stops_before_authorization(control):
    p, sent = pool(control)
    result = p.dispatch("check", "T3", "omp", authorize=lambda _: pytest.fail("unexpected"))
    assert result["reason"] == "control_denied" and not sent
