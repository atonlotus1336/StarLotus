"""Unit tests for progressive L1-L5 execution, fixed lean prompts, monotonic gate, and L5 decomposition."""
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib import assistance as a, level_runtime as rt


@pytest.fixture(autouse=True)
def isolated_controls(tmp_path, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path / "packs.json"))
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(tmp_path / "reply.json"))


def test_progressive_compose_keeps_lean_prompt_fixed_across_levels():
    """Change 1: Prompt overhead stays fixed at lean L1 size from L1 through L5."""
    costs = []
    texts = []
    for lvl in range(1, 6):
        choice = a.select("fix a bug", str(lvl), used=200, level_profile=True)
        plan = rt.compose(
            "fix a bug",
            choice,
            window=4096,
            used=200,
            reply=choice["reply_tokens"],
            passages=["note: x >= 1"],
            progressive=True,
        )
        assert plan["progressive"] is True
        assert plan["stages"] == list(rt.PROGRESSIVE_STAGES[:lvl])
        assert rt.LEAN_BRIEF in plan["guidance"]
        costs.append(plan["cost"])
        texts.append(plan["guidance"])
    # Fixed lean prompt across all 5 levels — zero prompt inflation!
    assert len(set(costs)) == 1
    assert len(set(texts)) == 1
    # Must be strictly smaller than legacy L5 prompt bloat
    legacy_choice = a.select("fix a bug", "5", used=200, level_profile=True)
    legacy_l5 = rt.compose(
        "fix a bug",
        legacy_choice,
        window=4096,
        used=200,
        reply=legacy_choice["reply_tokens"],
        passages=["note: x >= 1"],
        progressive=False,
    )
    assert costs[-1] < legacy_l5["cost"]


def test_progressive_early_exit_on_l1_pass():
    """Change 3: When L1 passes deterministic checks, L5 stops immediately after 1 call."""
    seen = []

    def propose(req):
        seen.append(req["stage"])
        return "good"

    res = rt.progressive_run(
        5,
        propose,
        lambda p: True if p == "good" else "bad",
        escalate=lambda *_: pytest.fail("escalate must not run after L1 pass"),
        decompose=lambda *_: pytest.fail("decompose must not run after L1 pass"),
    )
    assert res["status"] == "checked"
    assert res["proposal"] == "good"
    assert res["stage"] == "direct"
    assert res["calls"] == 1
    assert seen == ["direct"]


def test_progressive_monotonic_gate_prevents_regressions():
    """Change 3: A worse candidate at L3/L4 never overwrites a higher-scoring L2 candidate."""
    scores = {"v1": 1, "v2": 5, "v3": 2, "v4": 0}
    stages = []

    def propose(req):
        stages.append((req["stage"], req["sample"]))
        return {"direct": "v1", "repair": "v2", "escalate": "v3", "best_of_n": "v4"}[req["stage"]]

    res = rt.progressive_run(
        4,
        propose,
        lambda p: f"score={scores[p]}",
        score=lambda p: scores[p],
        escalate=lambda fail, prev: {"extra": "context"},
        samples=3,
    )
    assert res["status"] == "withheld"
    assert res["proposal"] is None
    assert res["best_proposal"] == "v2"
    assert res["best_score"] == 5
    assert res["stage"] == "repair"
    assert res["calls"] == 6  # 1 direct + 1 repair + 1 escalate + 3 best_of_n


def test_progressive_stages_l2_l3_l4_l5_recover_in_order():
    """Change 2: Each stage recovers failures that prior stages miss."""
    # L2 repair recovers
    r2 = rt.progressive_run(
        2,
        lambda req: "fixed" if req["stage"] == "repair" and req["failure"] == "missing x" else "broken",
        lambda p: True if p == "fixed" else "missing x",
    )
    assert r2["status"] == "checked" and r2["stage"] == "repair" and r2["calls"] == 2

    # L3 surgical context escalation recovers
    r3 = rt.progressive_run(
        3,
        lambda req: "fixed" if req["stage"] == "escalate" and req["context"] == "callee_def" else "broken",
        lambda p: True if p == "fixed" else "unknown callee",
        escalate=lambda fail, prev: "callee_def",
    )
    assert r3["status"] == "checked" and r3["stage"] == "escalate" and r3["calls"] == 3

    # L4 verifier-guided Best-of-N recovers on sample 3 and early-exits before sample 4
    r4 = rt.progressive_run(
        4,
        lambda req: "fixed" if req["stage"] == "best_of_n" and req["sample"] == 3 else "broken",
        lambda p: True if p == "fixed" else "wrong boundary",
        escalate=lambda fail, prev: "ctx",
        samples=4,
    )
    assert r4["status"] == "checked" and r4["stage"] == "best_of_n" and r4["calls"] == 6

    # L5 decomposition recovers multi-target task with strict format anchored
    seen_fmt = []

    def decomp(fail, prev, ctx, strict_fmt):
        seen_fmt.append(strict_fmt)
        return "fixed_multi"

    r5 = rt.progressive_run(
        5,
        lambda req: "broken",
        lambda p: True if p == "fixed_multi" else "multi-file error",
        escalate=lambda fail, prev: "ctx",
        decompose=decomp,
        samples=2,
        strict_format="bare_expression_json",
    )
    assert r5["status"] == "checked" and r5["stage"] == "decompose"
    assert seen_fmt == ["bare_expression_json"]


def test_progressive_review_l2_retry_and_l5_multifile_decomposition(tmp_path):
    """Changes 2, 3, 4: review(progressive=True) enables L2 retry and L5 per-file decomposition."""
    root = tmp_path / "src"
    root.mkdir()
    (root / "a.py").write_bytes(b"def f(x):\n    return x > 10\n")
    (root / "b.py").write_bytes(b"def g(y):\n    return y // 8\n")
    sha_a = hashlib.sha256((root / "a.py").read_bytes()).hexdigest()
    sha_b = hashlib.sha256((root / "b.py").read_bytes()).hexdigest()

    rules = [
        {"file": "a.py", "validators": {"functions": {"f": ["x"]}}},
        {"file": "b.py", "validators": {"functions": {"g": ["y"]}}},
    ]

    # 1) L2 progressive review retries once and succeeds (legacy L2 had retry=False)
    l2_calls = []

    def l2_propose(req):
        l2_calls.append((req["stage"], req["failure"]))
        if req["failure"] is None:
            return [{"file": "a.py", "sha256": sha_a, "content": "def f(z):\n    return z >= 10\n"}]
        return [{"file": "a.py", "sha256": sha_a, "content": "def f(x):\n    return x >= 10\n"}]

    res2 = rt.review(root, [rules[0]], l2_propose, level=2, progressive=True)
    assert res2["status"] == "checked" and len(l2_calls) == 2 and l2_calls[1][0] == "repair"

    # 2) L5 progressive review decomposes a failing 2-file batch into isolated per-file proposals
    good_a = {"file": "a.py", "sha256": sha_a, "content": "def f(x):\n    return x >= 10\n"}
    good_b = {"file": "b.py", "sha256": sha_b, "content": "def g(y):\n    return (y + 7) // 8\n"}
    sub_targets = []

    def multi_propose(req):
        # Single-target decomposed calls pass a dict with target_file; batch calls fail
        if isinstance(req, dict) and req.get("target_file") == "a.py":
            sub_targets.append("a.py")
            return [good_a]
        if isinstance(req, dict) and req.get("target_file") == "b.py":
            sub_targets.append("b.py")
            return [good_b]
        # Whole-batch attempts fail to parse/match (simulating small LLM choking on 2 files at once)
        return [{"file": "a.py", "sha256": sha_a, "content": "def broken("}]

    res5 = rt.review(
        root,
        rules,
        multi_propose,
        level=5,
        controls=lambda drafts: b">=" in drafts["a.py"] and b"+ 7" in drafts["b.py"],
        progressive=True,
        samples=2,
    )
    assert res5["status"] == "checked"
    assert res5["stage"] == "decompose"
    assert sub_targets == ["a.py", "b.py"]
    assert res5["proposal"] == [good_a, good_b]


def test_assistance_cli_and_prepare_progressive_flag(tmp_path):
    opts = SimpleNamespace(
        skills=True,
        progressive=True,
        used=0,
        reply=None,
        window=4096,
        model=None,
        level="5",
        assessment=None,
        code_index=None,
        source_root=None,
        index_project=None,
        reply_style="auto",
    )
    p5 = a.prepare("coordinate changes", opts)
    opts.level = "1"
    p1 = a.prepare("coordinate changes", opts)
    assert p5["progressive"] is True and p1["progressive"] is True
    assert p5["stages"] == list(rt.PROGRESSIVE_STAGES)
    assert p1["stages"] == ["direct"]
    # Fixed lean guidance text across L1 and L5
    assert p5["guidance"] == p1["guidance"]
