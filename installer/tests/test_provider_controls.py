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


rules = load("rules")


def test_live_deny_and_preserve_local_rules(tmp_path):
    config = tmp_path / "policy.json"
    targets = [tmp_path / name for name in ("one", "two")]
    for path in targets:
        path.write_bytes(f"local\r\n{rules.START}\r\nold\r\n{rules.END}\r\nkeep".encode())
    policy = rules.SharedRules(config, targets)
    assert not policy.allows(OFFER)
    config.write_text('{"deny":[],"instructions":"new"}')
    p, sent = pool(policy.allows)

    def restrict(_):
        config.write_text('{"deny":["omp"],"instructions":"updated"}')
        return True

    assert p.dispatch("block", "T3", "omp", authorize=restrict)["reason"] == "control_denied"
    assert not sent
    for path in targets:
        assert path.read_bytes() == f"local\r\n{rules.START}\r\nupdated\r\n{rules.END}\r\nkeep".encode()
    stamp = targets[0].stat().st_mtime_ns
    assert policy.sync() == {"omp"} and targets[0].stat().st_mtime_ns == stamp


@pytest.mark.parametrize("raw", ['{}', '{"deny":[],"deny":[],"instructions":""}',
                                 '{"deny":[],"instructions":"","allow":["omp"]}',
                                 '{"deny":["typo"],"instructions":""}'])
def test_bad_policy_blocks(tmp_path, raw):
    config = tmp_path / "policy.json"
    config.write_text(raw)
    assert not rules.SharedRules(config).allows(OFFER)


def test_invalid_mirror_and_failed_replace_preserve_prior_files(tmp_path, monkeypatch):
    config, first, second = [tmp_path / x for x in ("config", "first", "second")]
    config.write_text('{"deny":[],"instructions":"new"}')
    old = f"{rules.START}\n{rules.END}".encode()
    first.write_bytes(old)
    second.write_bytes(old * 2)
    policy = rules.SharedRules(config, [first, second])
    assert not policy.allows(OFFER) and first.read_bytes() == old
    second.write_bytes(old)
    replace = rules._replace

    def fail(path, *args):
        if path == second:
            raise PermissionError
        replace(path, *args)

    monkeypatch.setattr(rules, "_replace", fail)
    assert not policy.allows(OFFER) and first.read_bytes() == second.read_bytes() == old


sandbox = load("sandbox")


def sandbox_fixture(tmp_path, **changes):
    root = tmp_path / "work"
    workspace = root / "project"
    workspace.mkdir(parents=True, exist_ok=True)
    image = "sha256:" + "a" * 64

    def inspect(job, challenge):
        state = dict.fromkeys(sandbox.CHECKS, True)
        state.update(job=job, scope=OFFER, image=image, challenge=challenge, workspace=workspace)
        state.update(changes)
        return state

    return sandbox.Sandbox(OFFER, root, image, inspect, confirmed=True)


@pytest.mark.parametrize("field", sandbox.CHECKS)
def test_sandbox_rejects_non_boolean_attestation(tmp_path, field):
    box = sandbox_fixture(tmp_path, **{field: 1})
    assert not box.allows(dict(OFFER, job="trial"))


def test_sandbox_scope_and_root_are_checked_again(tmp_path):
    box = sandbox_fixture(tmp_path)
    job = dict(OFFER, job="trial")
    assert box.allows(job)
    assert not box.allows(dict(job, identity="different"))
    for changes in [dict(workspace=tmp_path), dict(workspace=box.root),
                    dict(workspace=box.root / "missing"), dict(workspace="relative"),
                    dict(challenge="old"), dict(job="wrong"), dict(image="latest"),
                    dict(scope=dict(OFFER, runtime="other"))]:
        assert not sandbox_fixture(tmp_path, **changes).allows(job)
    p, sent = pool(box.allows)

    def remove_workspace(_):
        (box.root / "project").rmdir()
        return True

    result = p.dispatch("trial", "T3", "omp", authorize=remove_workspace)
    assert result["reason"] == "control_denied" and not sent


def test_sandbox_requires_confirmation(tmp_path):
    with pytest.raises(ValueError):
        sandbox.Sandbox(OFFER, tmp_path, "sha256:" + "a" * 64, lambda *_: {})


def test_pinned_reviewer_cache(tmp_path):
    import hashlib
    data = b"Check the affected tests."
    digest = hashlib.sha256(data).hexdigest()
    cache = load("reviewers").ReviewerCache(tmp_path, {"review": digest})
    check = cache.require("review")
    herdr = dict(OFFER, provider="herdr", role="review", lane="S1")
    assert not check(herdr)
    with pytest.raises(ValueError):
        cache.install("review", b"other")
    cache.install("review", data)
    assert cache.read("review") == data.decode() and check(herdr)
    (tmp_path / (digest + ".md")).write_bytes(b"changed")
    assert not check(herdr) and not cache.require("unknown")(herdr)
    with pytest.raises(ValueError):
        load("reviewers").ReviewerCache(tmp_path, {"../other": digest})


@pytest.mark.parametrize("change", [{"result": "BLOCKED"}, {"workers": [{"status": "LOGIN_REQUIRED"}]},
                                    {"workers": []}, {"workers": [None]}, {"orca": None}])
def test_worker_failure_overrides_ready_row(change):
    row = dict(harness="editor", state="ACTIVE", runtime="READY", switch="full",
               qualification="production", qualification_reason="VALID")
    report = dict(result="READY", orca=dict(rows=[row]))
    good = [dict(status="READY"), dict(status="READY")]
    assert api.native_check("orca", dict(report, workers=good), "editor")
    assert not api.native_check("orca", {**report, **change}, "editor")
    row.pop("qualification_reason")
    assert not api.native_check("orca", report, "editor")


def test_controls_shipped_in_standalone_pack(tmp_path):
    import sys
    import zipfile
    sys.path.insert(0, str(MODULE.parents[1]))
    try:
        from installer import parts
    finally:
        sys.path.pop(0)
    cat = parts.catalog()
    bundle = parts.assemble(MODULE.parents[1], cat, parts.select(cat, ["execution-providers"]))
    archive = tmp_path / "pack.zip"
    archive.write_bytes(parts.archive(bundle))
    with zipfile.ZipFile(archive) as z:
        z.extractall(tmp_path)
    folder = tmp_path / "starlotus-parts/modules/execution-providers"
    for name in ("owner", "rules", "sandbox", "reviewers", "providers"):
        assert load(name, folder)
