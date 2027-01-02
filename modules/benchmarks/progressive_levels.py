"""Live benchmark for upgraded StarLotus progressive L1-L5 runtime on unseen multi-file projects.

Directly exercises StarLotus's actual upgraded modules:
- installer/lib/assistance.py (`select`, `prepare(..., progressive=True)`)
- installer/lib/level_runtime.py (`compose(..., progressive=True)`, `progressive_run`)
- modules/marm/index.py & modules/marm/context.py (local cited retrieval + escalation)
- modules/execution-efficiency/efficiency.py (deterministic knapsack context budgeting)
- modules/change-tools/validators.py (deterministic Python syntax validation)

Evaluates 12 unseen single-bug tasks (Suite D) and 8 unseen two-bug multi-file tasks (Suite E)
across 4 brand-new projects (billing, scheduler, gateway, cache) with strict held-out extra_checks.
"""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(HERE),
    str(ROOT / "modules" / "marm"),
    str(ROOT / "modules" / "execution-efficiency"),
    str(ROOT / "modules" / "change-tools"),
]

from installer.lib import assistance as assist
from installer.lib import level_runtime as lrt
import efficiency
import repair_loop
import repair_trial
import validators
from context import contextualize

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

# 4 brand-new unseen multi-file projects (12 single-bug tasks + 12 healthy sibling controls)
UNSEEN_PROJECTS = [
    {
        "project": "billing",
        "functions": [
            {
                "file": "invoice.py", "name": "discount", "arg": "cents",
                "reference": "cents >= 10000", "broken": "cents > 10000",
                "issue": "Volume discount rejects invoices right at the minimum threshold.",
                "given": "Volume discount eligibility for an invoice total in cents.",
                "expect": "Qualify when the invoice total is at least 10000 cents.",
                "checks": [[0, False], [9999, False], [10000, True], [15000, True]],
            },
            {
                "file": "invoice.py", "name": "tax_cents", "arg": "subtotal",
                "reference": "subtotal * 8 // 100", "broken": "subtotal * 10 // 100",
                "issue": "Sales tax calculation overcharges invoices by two percentage points.",
                "given": "Integer sales tax in cents for an invoice subtotal.",
                "expect": "Multiply subtotal by 8 and integer-divide by 100.",
                "checks": [[0, 0], [50, 4], [100, 8], [250, 20]],
            },
            {
                "file": "quota.py", "name": "blocks", "arg": "gigabytes",
                "reference": "(gigabytes + 3) // 4", "broken": "gigabytes // 4",
                "issue": "Storage billing drops partial four-gigabyte blocks.",
                "given": "Billable four-gigabyte storage blocks for usage in gigabytes.",
                "expect": "Each block covers 4 GB. Count any partially used block as a full block.",
                "checks": [[0, 0], [1, 1], [4, 1], [5, 2], [11, 3]],
            },
            {
                "file": "quota.py", "name": "starter", "arg": "seats",
                "reference": "seats <= 25",
                "given": "Starter plan seat cap.",
                "expect": "Allow up to and including 25 seats.",
                "checks": [[1, True], [25, True], [26, False]],
            },
            {
                "file": "credits.py", "name": "bonus", "arg": "points",
                "reference": "points // 200",
                "given": "Loyalty bonus vouchers earned from points.",
                "expect": "Grant one voucher per full 200 points.",
                "checks": [[199, 0], [200, 1], [599, 2]],
            },
            {
                "file": "credits.py", "name": "grace", "arg": "days",
                "reference": "days < 14",
                "given": "Late payment grace period in days.",
                "expect": "Start at day 0; day 14 is past due.",
                "checks": [[0, True], [13, True], [14, False]],
            },
        ],
    },
    {
        "project": "scheduler",
        "functions": [
            {
                "file": "cron.py", "name": "minutes", "arg": "seconds",
                "reference": "(seconds + 59) // 60", "broken": "seconds // 60",
                "issue": "Job runtime rounds down to zero minutes for short runs.",
                "given": "Billed runtime in whole minutes from elapsed seconds.",
                "expect": "Each minute is 60 seconds; round any partial minute up.",
                "checks": [[0, 0], [1, 1], [60, 1], [61, 2], [125, 3]],
            },
            {
                "file": "cron.py", "name": "delay", "arg": "attempt",
                "reference": "attempt * 15", "broken": "attempt * 5",
                "issue": "Retry delay waits only a third of the configured interval.",
                "given": "Linear retry backoff in seconds for a retry attempt number.",
                "expect": "Wait 15 seconds per attempt number.",
                "checks": [[0, 0], [1, 15], [3, 45], [4, 60]],
            },
            {
                "file": "slots.py", "name": "bucket", "arg": "tick",
                "reference": "tick % 16", "broken": "tick % 12",
                "issue": "Ring buffer bucket wraps around four ticks too early.",
                "given": "Ring buffer slot index for a monotonic scheduler tick.",
                "expect": "Cycle cleanly across 16 slots numbered 0 through 15.",
                "checks": [[0, 0], [15, 15], [16, 0], [19, 3], [32, 0]],
            },
            {
                "file": "slots.py", "name": "urgent", "arg": "lag",
                "reference": "lag >= 30",
                "given": "Urgent alert threshold for queue lag in seconds.",
                "expect": "Escalate at 30 seconds or more.",
                "checks": [[29, False], [30, True], [90, True]],
            },
            {
                "file": "workers.py", "name": "batches", "arg": "jobs",
                "reference": "jobs // 10",
                "given": "Complete ten-job batches available.",
                "expect": "Count full groups of 10 jobs.",
                "checks": [[9, 0], [10, 1], [29, 2]],
            },
            {
                "file": "workers.py", "name": "heartbeat", "arg": "tick",
                "reference": "tick % 5 == 0",
                "given": "Heartbeat schedule on ticks.",
                "expect": "Emit every fifth tick starting at zero.",
                "checks": [[0, True], [4, False], [5, True]],
            },
        ],
    },
    {
        "project": "gateway",
        "functions": [
            {
                "file": "limits.py", "name": "allow", "arg": "tokens",
                "reference": "tokens >= 5", "broken": "tokens > 5",
                "issue": "Rate limiter denies requests when the bucket holds the exact cost.",
                "given": "Token bucket admission check for a five-token request.",
                "expect": "Allow the request when at least 5 tokens are available.",
                "checks": [[0, False], [4, False], [5, True], [8, True]],
            },
            {
                "file": "limits.py", "name": "fresh", "arg": "age",
                "reference": "age < 60", "broken": "age <= 60",
                "issue": "Auth token freshness window accepts expired sixty-second tokens.",
                "given": "Freshness check for a token age in seconds.",
                "expect": "Tokens live under 60 seconds; age 60 is expired.",
                "checks": [[0, True], [59, True], [60, False], [61, False]],
            },
            {
                "file": "routing.py", "name": "shard", "arg": "uid",
                "reference": "(uid - 1) % 4", "broken": "uid % 4",
                "issue": "User ID sharding maps the first user to shard one instead of zero.",
                "given": "Zero-based shard assignment across four shards for 1-based user IDs.",
                "expect": "User IDs start at 1; map ID 1 to shard 0, cycling modulo 4.",
                "checks": [[1, 0], [2, 1], [4, 3], [5, 0], [9, 0]],
            },
            {
                "file": "routing.py", "name": "retryable", "arg": "status",
                "reference": "status >= 500",
                "given": "Upstream HTTP status retry policy.",
                "expect": "Retry 500 and above.",
                "checks": [[499, False], [500, True], [503, True]],
            },
            {
                "file": "metrics.py", "name": "sample", "arg": "seq",
                "reference": "seq % 20 == 0",
                "given": "Telemetry sampling rule.",
                "expect": "Sample every twentieth request starting at 0.",
                "checks": [[0, True], [19, False], [20, True]],
            },
            {
                "file": "metrics.py", "name": "kb", "arg": "bytes_len",
                "reference": "bytes_len // 1024",
                "given": "Whole kilobytes in payload size.",
                "expect": "Integer-divide bytes by 1024.",
                "checks": [[1023, 0], [1024, 1], [3072, 3]],
            },
        ],
    },
    {
        "project": "cache",
        "functions": [
            {
                "file": "ttl.py", "name": "expired", "arg": "elapsed",
                "reference": "elapsed > 300", "broken": "elapsed > 180",
                "issue": "Cache entries expire two minutes earlier than the five-minute TTL.",
                "given": "TTL expiration predicate for elapsed seconds.",
                "expect": "Expire only strictly after 300 seconds.",
                "checks": [[0, False], [181, False], [300, False], [301, True]],
            },
            {
                "file": "ttl.py", "name": "chunks", "arg": "size",
                "reference": "(size + 4095) // 4096", "broken": "size // 4096",
                "issue": "Slab chunk allocator under-allocates for non-aligned payload sizes.",
                "given": "Number of 4096-byte chunks required for a payload size.",
                "expect": "Each chunk holds 4096 bytes; round up partial chunks.",
                "checks": [[0, 0], [1, 1], [4096, 1], [4097, 2], [9000, 3]],
            },
            {
                "file": "evict.py", "name": "page_of", "arg": "rank",
                "reference": "(rank - 1) // 20", "broken": "rank // 20",
                "issue": "Eviction index puts rank twenty onto page one instead of page zero.",
                "given": "Zero-based page index for 1-based cache entry rank with 20 per page.",
                "expect": "Ranks start at 1; ranks 1..20 belong to page 0, 21..40 to page 1.",
                "checks": [[1, 0], [19, 0], [20, 0], [21, 1], [40, 1]],
            },
            {
                "file": "evict.py", "name": "pressure", "arg": "entries",
                "reference": "entries >= 128",
                "given": "Eviction pressure trigger on entry count.",
                "expect": "Trigger at 128 entries or more.",
                "checks": [[127, False], [128, True], [256, True]],
            },
            {
                "file": "store.py", "name": "weight", "arg": "items",
                "reference": "items * 64",
                "given": "Estimated metadata bytes for cached items.",
                "expect": "Count 64 bytes per item.",
                "checks": [[0, 0], [2, 128], [10, 640]],
            },
            {
                "file": "store.py", "name": "compact", "arg": "writes",
                "reference": "writes % 50 == 0",
                "given": "Log compaction trigger.",
                "expect": "Compact every 50 writes starting at 0.",
                "checks": [[0, True], [49, False], [50, True]],
            },
        ],
    },
]

UNSEEN_TWO_BUG_PAIRS = [
    ("billing", "discount", "blocks"),
    ("billing", "tax_cents", "blocks"),
    ("scheduler", "minutes", "bucket"),
    ("scheduler", "delay", "bucket"),
    ("gateway", "allow", "shard"),
    ("gateway", "fresh", "shard"),
    ("cache", "expired", "page_of"),
    ("cache", "chunks", "page_of"),
]

MULTI_FORMAT = {
    "type": "object",
    "properties": {
        "edits": {
            "type": "array",
            "items": repair_trial.FORMAT,
            "minItems": 1,
            "maxItems": 3,
        }
    },
    "required": ["edits"],
    "additionalProperties": False,
}


def call_ollama(model, messages, fmt, *, num_ctx=4096, num_predict=112, temperature=0.0, seed=410):
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "format": fmt,
        "options": {
            "num_ctx": num_ctx,
            "num_predict": num_predict,
            "temperature": temperature,
            "seed": seed,
        },
    }
    if model.startswith(("qwen3:", "deepseek-r1:")):
        payload["think"] = False
    t0 = time.monotonic()
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return {
            "content": data["message"]["content"],
            "stop": data.get("done_reason", "unknown"),
            "inputs": int(data.get("prompt_eval_count", 0)),
            "outputs": int(data.get("eval_count", 0)),
            "ms": round((time.monotonic() - t0) * 1000),
        }
    except Exception as exc:
        return {
            "content": "",
            "stop": type(exc).__name__,
            "inputs": 0,
            "outputs": 0,
            "ms": round((time.monotonic() - t0) * 1000),
        }


def syntax_ok(expr):
    try:
        validators.DEFAULT.validate(f"def _f():\n    return ({expr})\n".encode("utf-8"), {"python": {}})
        return True
    except Exception:
        return False


def budget_notes(notes, window=2048, reply=128, base_tokens=450):
    items = [{"id": "base", "tokens": max(1, base_tokens), "required": True, "priority": 100}]
    for i, (_, text) in enumerate(notes):
        items.append({"id": f"n{i}", "tokens": max(1, len(text.encode("utf-8")) // 3), "required": False, "priority": 90 - i})
    plan = efficiency.plan({"window": window, "reply": reply, "items": items})
    keep = set(plan["include"])
    return [notes[i] for i in range(len(notes)) if f"n{i}" in keep]


def eval_single(funcs, base, raw, stop, *, include_extra=True):
    before = repair_trial.failures(funcs, base)
    if stop != "stop":
        return {"status": "incomplete", "dev_pass": False, "heldout_pass": False, "dev_score": -2, "regs": [], "diag": "Truncated output. Return concise JSON."}
    try:
        ed = json.loads(raw)
        if not (isinstance(ed, dict) and set(ed) == set(repair_trial.FIELDS) and all(type(v) is str for v in ed.values())):
            raise ValueError("malformed")
        fn = ed["function"].strip()
        fl = ed["file"].strip()
        expr = ed["expression"].strip()
        if not any(f["file"] == fl and f["name"] == fn for f in funcs):
            return {"status": "invalid", "dev_pass": False, "heldout_pass": False, "dev_score": -1, "regs": [], "diag": f"Unknown file/function ({fl}, {fn})."}
        if not syntax_ok(expr):
            return {"status": "invalid", "dev_pass": False, "heldout_pass": False, "dev_score": -1, "regs": [], "diag": "Invalid expression syntax (no def, no return keyword)."}
        cand = {**base, fn: expr}
        bad = repair_trial.failures(funcs, cand)
        regs = sorted(set(bad) - set(before))
        total = sum(len(f["checks"]) for f in funcs)
        dev_score = (total - len(bad)) - 10 * len(regs)
        heldout_pass = False
        if include_extra:
            extra_bad = repair_trial.failures(repair_loop.extra_checks(funcs), cand)
            heldout_pass = (not bad) and (not extra_bad)
        diag = ""
        if bad:
            fn_name, idx_s = (regs or bad)[0].rsplit(".", 1)
            fobj = next(f for f in funcs if f["name"] == fn_name)
            x, exp = fobj["checks"][int(idx_s)]
            tag = "Regression" if regs else "Test failed"
            diag = f"{tag}: {fn_name}({x}) must return {exp!r}."
        return {
            "status": "tested", "cand": cand, "raw": raw, "dev_pass": not bad,
            "heldout_pass": heldout_pass, "dev_score": dev_score, "regs": regs, "diag": diag,
        }
    except Exception:
        return {"status": "invalid", "dev_pass": False, "heldout_pass": False, "dev_score": -1, "regs": [], "diag": "Invalid JSON or disallowed expression syntax."}


def eval_multi(funcs, base, cand_or_raw, stop="stop"):
    before = repair_trial.failures(funcs, base)
    if isinstance(cand_or_raw, dict) and "__cand__" in cand_or_raw:
        cand = cand_or_raw["__cand__"]
    else:
        if stop != "stop":
            return {"status": "incomplete", "dev_pass": False, "heldout_pass": False, "dev_score": -2, "regs": [], "diag": "Truncated output."}
        try:
            obj = json.loads(cand_or_raw)
            edits = obj.get("edits") if isinstance(obj, dict) else None
            if not isinstance(edits, list) or not edits:
                raise ValueError("no edits")
            cand = dict(base)
            for ed in edits:
                if not (isinstance(ed, dict) and set(ed) == set(repair_trial.FIELDS) and all(type(v) is str for v in ed.values())):
                    raise ValueError("bad edit")
                if not any(f["file"] == ed["file"] and f["name"] == ed["function"] for f in funcs):
                    raise ValueError("unknown fn")
                if not syntax_ok(ed["expression"]):
                    raise ValueError("bad syntax")
                cand[ed["function"]] = ed["expression"].strip()
        except Exception:
            return {"status": "invalid", "dev_pass": False, "heldout_pass": False, "dev_score": -1, "regs": [], "diag": "Invalid JSON or syntax."}
    try:
        bad = repair_trial.failures(funcs, cand)
    except Exception:
        return {"status": "invalid", "dev_pass": False, "heldout_pass": False, "dev_score": -1, "regs": [], "diag": "Disallowed expression syntax."}
    regs = sorted(set(bad) - set(before))
    total = sum(len(f["checks"]) for f in funcs)
    dev_score = (total - len(bad)) - 10 * len(regs)
    extra_bad = repair_trial.failures(repair_loop.extra_checks(funcs), cand)
    diag = ""
    if bad:
        fn_name, idx_s = (regs or bad)[0].rsplit(".", 1)
        fobj = next(f for f in funcs if f["name"] == fn_name)
        x, exp = fobj["checks"][int(idx_s)]
        diag = f"Still failing: {fn_name}({x}) must return {exp!r}."
    return {
        "status": "tested", "cand": cand, "dev_pass": not bad,
        "heldout_pass": (not bad) and (not extra_bad), "dev_score": dev_score, "regs": regs, "diag": diag,
    }


def run_suite_d_unseen_single(model, tmp_dir):
    """12 unseen single-bug tasks: Legacy StarLotus L1-L5 vs Upgraded Progressive StarLotus L1-L5."""
    legacy = {lvl: Counter() for lvl in range(1, 6)}
    progressive = {lvl: Counter() for lvl in range(1, 6)}

    for project in UNSEEN_PROJECTS:
        key, funcs = project["project"], project["functions"]
        entries = repair_trial.records(key, funcs)
        pdir = tmp_dir / key; pdir.mkdir()
        idx = repair_trial.make_index(pdir, key, entries)
        refs = {f["name"]: f["reference"] for f in funcs}
        assert not repair_trial.failures(funcs, refs), f"bad reference in {key}"

        for target in funcs:
            if "broken" not in target:
                continue
            name = target["name"]
            base = dict(refs, **{name: target["broken"]})
            notes1 = [(r["id"], r["excerpt"]) for r in contextualize(idx, "[behavior] " + target["issue"], limit=1)["evidence"]]
            notes3 = budget_notes([(r["id"], r["excerpt"]) for r in contextualize(idx, "[behavior] " + target["issue"], limit=3)["evidence"]])

            # --- LEGACY STARLOTUS L1-L5 ---
            for lvl in range(1, 6):
                choice = assist.select(target["issue"], str(lvl), used=768, level_profile=True)
                limit = choice["reply_tokens"]
                plan = lrt.compose(target["issue"], choice, window=4096, used=768, reply=limit, passages=[t for _, t in notes1])
                msg = repair_trial.prompt(target["issue"], funcs, base, notes1) + "\n" + plan["guidance"]
                res = call_ollama(model, [{"role": "user", "content": msg}], repair_trial.FORMAT, num_predict=limit, temperature=0.0, seed=410)
                ev = eval_single(funcs, base, res["content"], res["stop"])
                c = legacy[lvl]
                c["total"] += 1; c["dev_pass"] += int(ev["dev_pass"]); c["pass"] += int(ev["heldout_pass"])
                c["invalid"] += int(ev["status"] in ("invalid", "incomplete")); c["regs"] += int(bool(ev["regs"]))
                c["inputs"] += res["inputs"]; c["outputs"] += res["outputs"]; c["calls"] += 1; c["ms"] += res["ms"]

            # --- UPGRADED PROGRESSIVE STARLOTUS L1-L5 (via actual lrt.compose(progressive=True) + lrt.progressive_run) ---
            choice_p = assist.select(target["issue"], "5", used=768, level_profile=True)
            plan_p = lrt.compose(
                target["issue"], choice_p, window=4096, used=768, reply=choice_p["reply_tokens"],
                passages=[t for _, t in notes1], progressive=True,
            )
            # Fixed lean L1 guidance hint kept across all levels!
            lean_hint = lrt.LEAN_BRIEF
            p1_prompt = repair_trial.prompt(target["issue"], funcs, base, notes1) + "\n" + lean_hint
            p3_prompt = repair_trial.prompt(target["issue"], funcs, base, notes3) + "\n" + lean_hint

            # Run ONE level-5 progressive_run and record exact cumulative snapshots at L1..L5!
            usage_by_stage = []
            snapshots = {}
            cum = Counter()
            best_snap = None

            def track_stage_snapshot(stage_lvl, ev_obj):
                nonlocal best_snap
                if best_snap is None or (ev_obj["dev_pass"] and not best_snap["dev_pass"]) or (not best_snap["dev_pass"] and ev_obj["dev_score"] > best_snap["dev_score"]):
                    best_snap = ev_obj
                snapshots[stage_lvl] = (best_snap, cum.copy())

            def propose(req):
                stage = req["stage"]
                if stage == "direct":
                    msg, temp, seed = p1_prompt, 0.0, 410
                elif stage == "repair":
                    prev_raw = req["previous"]["raw"] if isinstance(req["previous"], dict) else ""
                    msg = p1_prompt + f"\nPrevious JSON: {prev_raw[:220]}\n{req['failure']} Fix the expression and return JSON only."
                    temp, seed = 0.0, 411
                elif stage == "escalate":
                    ctx = req["context"]
                    prev_raw = req["previous"]["raw"] if isinstance(req["previous"], dict) else ""
                    msg = p3_prompt + f"\n{ctx}\nPrevious attempt: {prev_raw[:200]}\n{req['failure']} Return corrected JSON."
                    temp, seed = 0.0, 412
                else:  # best_of_n
                    ctx = req["context"] or ""
                    msg = p3_prompt + f"\n{ctx}\n{req['failure']} Check arithmetic/boundary carefully. Return corrected JSON."
                    temp, seed = 0.45, 450 + req["sample"]
                r = call_ollama(model, [{"role": "user", "content": msg}], repair_trial.FORMAT, num_predict=112, temperature=temp, seed=seed)
                cum.update(inputs=r["inputs"], outputs=r["outputs"], calls=1, ms=r["ms"])
                ev_obj = eval_single(funcs, base, r["content"], r["stop"])
                ev_obj["raw"] = r["content"]
                lvl_map = {"direct": 1, "repair": 2, "escalate": 3, "best_of_n": 4}
                track_stage_snapshot(lvl_map[stage], ev_obj)
                return ev_obj

            def escalate_fn(fail, prev):
                failing_fn = repair_trial.failures(funcs, base)[0].rsplit(".", 1)[0]
                fobj = next(f for f in funcs if f["name"] == failing_fn)
                return f"Failing function located by tests: {fobj['file']} :: def {fobj['name']}({fobj['arg']}): return {base[failing_fn]}"

            def decompose_fn(fail, prev, extra_ctx, strict_format):
                failing_fn = repair_trial.failures(funcs, base)[0].rsplit(".", 1)[0]
                fobj = next(f for f in funcs if f["name"] == failing_fn)
                exact_note = next((e["text"] for e in entries if e["id"] == failing_fn), "")
                iso = repair_trial.prompt(fobj["issue"], [fobj], {failing_fn: base[failing_fn]}, [(failing_fn, exact_note)]) + "\n" + lean_hint
                best_ev = prev
                last_diag = fail or ""
                for k in range(3):
                    msg = iso if k == 0 else iso + f"\n{last_diag} Replace ONLY the return expression (no def, no return keyword)."
                    r = call_ollama(model, [{"role": "user", "content": msg}], repair_trial.FORMAT, num_predict=112, temperature=0.0 if k == 0 else 0.45, seed=550 + k)
                    cum.update(inputs=r["inputs"], outputs=r["outputs"], calls=1, ms=r["ms"])
                    ev_k = eval_single(funcs, base, r["content"], r["stop"])
                    ev_k["raw"] = r["content"]
                    if ev_k["dev_score"] > best_ev["dev_score"]:
                        best_ev = ev_k
                    if ev_k["dev_pass"]:
                        break
                    last_diag = ev_k["diag"]
                track_stage_snapshot(5, best_ev)
                return best_ev

            lrt.progressive_run(
                5,
                propose,
                lambda ev_obj: True if ev_obj["dev_pass"] else (ev_obj["diag"] or "Failed tests"),
                score=lambda ev_obj: ev_obj["dev_score"],
                escalate=escalate_fn,
                decompose=decompose_fn,
                samples=4,
                strict_format="repair_trial_json",
            )
            # Fill early-exit levels with the exact snapshot where execution stopped!
            last_snap = None
            for lvl in range(1, 6):
                if lvl in snapshots:
                    last_snap = snapshots[lvl]
                ev_obj, u = last_snap
                c = progressive[lvl]
                c["total"] += 1; c["dev_pass"] += int(ev_obj["dev_pass"]); c["pass"] += int(ev_obj["heldout_pass"])
                c["invalid"] += int(ev_obj["status"] in ("invalid", "incomplete")); c["regs"] += int(bool(ev_obj["regs"]))
                c["inputs"] += u["inputs"]; c["outputs"] += u["outputs"]; c["calls"] += u["calls"]; c["ms"] += u["ms"]

    return legacy, progressive


def run_suite_e_unseen_multifile(model, tmp_dir):
    """8 unseen 2-bug multi-file repairs via actual lrt.progressive_run(level=5, decompose=...)."""
    by_proj = {p["project"]: p["functions"] for p in UNSEEN_PROJECTS}
    prog = {lvl: Counter() for lvl in range(1, 6)}

    for idx_p, (proj_name, fn1, fn2) in enumerate(UNSEEN_TWO_BUG_PAIRS):
        funcs = by_proj[proj_name]
        entries = repair_trial.records(proj_name, funcs)
        pdir = tmp_dir / f"e{idx_p}_{proj_name}"; pdir.mkdir()
        idx = repair_trial.make_index(pdir, proj_name, entries)
        refs = {f["name"]: f["reference"] for f in funcs}
        t1 = next(f for f in funcs if f["name"] == fn1)
        t2 = next(f for f in funcs if f["name"] == fn2)
        base = dict(refs, **{fn1: t1["broken"], fn2: t2["broken"]})
        combined_issue = f"Two bugs: (1) {t1['issue']} (2) {t2['issue']}"
        notes2 = [(r["id"], r["excerpt"]) for r in contextualize(idx, "[behavior] " + combined_issue, limit=2)["evidence"]]
        notes4 = budget_notes([(r["id"], r["excerpt"]) for r in contextualize(idx, "[behavior] " + combined_issue, limit=4)["evidence"]])
        lean_hint = lrt.LEAN_BRIEF

        def make_multi_prompt(notes):
            lines = ["Fix BOTH bugs in this Python project. " + combined_issue]
            if notes:
                lines.append("Requirements:")
                lines.extend(t for _, t in notes)
            for fl in sorted({f["file"] for f in funcs}):
                lines.append("# " + fl)
                for f in funcs:
                    if f["file"] == fl:
                        lines.append(f"def {f['name']}({f['arg']}): return {base[f['name']]}")
            lines.append(
                'Return JSON: {"edits": [{"file": "...", "function": "...", "expression": "..."}, ...]}. '
                "Replace ONLY the return expression (no def, no return keyword, no calls). " + lean_hint
            )
            return "\n".join(lines)

        p1 = make_multi_prompt(notes2)
        p3 = make_multi_prompt(notes4)
        cum = Counter()
        snapshots = {}
        best_snap = None

        def track(lvl, ev_obj):
            nonlocal best_snap
            if best_snap is None or (ev_obj["dev_pass"] and not best_snap["dev_pass"]) or (not best_snap["dev_pass"] and ev_obj["dev_score"] > best_snap["dev_score"]):
                best_snap = ev_obj
            snapshots[lvl] = (best_snap, cum.copy())

        def propose(req):
            stage = req["stage"]
            if stage == "direct":
                msg, temp, seed = p1, 0.0, 610
            elif stage == "repair":
                prev_raw = req["previous"].get("raw", "") if isinstance(req["previous"], dict) else ""
                msg = p1 + f"\nPrevious JSON: {prev_raw[:280]}\n{req['failure']} Fix both bugs in JSON."
                temp, seed = 0.0, 611
            elif stage == "escalate":
                msg = p3 + f"\n{req['context']}\n{req['failure']} Fix both bugs in JSON."
                temp, seed = 0.0, 612
            else:
                msg = p3 + f"\n{req['context'] or ''}\n{req['failure']} Fix both bugs carefully in JSON."
                temp, seed = 0.45, 650 + req["sample"]
            r = call_ollama(model, [{"role": "user", "content": msg}], MULTI_FORMAT, num_predict=200, temperature=temp, seed=seed)
            cum.update(inputs=r["inputs"], outputs=r["outputs"], calls=1, ms=r["ms"])
            ev_obj = eval_multi(funcs, base, r["content"], r["stop"])
            ev_obj["raw"] = r["content"]
            track({"direct": 1, "repair": 2, "escalate": 3, "best_of_n": 4}[stage], ev_obj)
            return ev_obj

        def escalate_fn(fail, prev):
            fail_fns = sorted({b.rsplit(".", 1)[0] for b in repair_trial.failures(funcs, base)})
            return f"Failing functions detected by tests: {', '.join(fail_fns)}."

        def decompose_fn(fail, prev, extra_ctx, strict_format):
            work_state = dict(base)
            fail_fns = sorted({b.rsplit(".", 1)[0] for b in repair_trial.failures(funcs, work_state)})
            for target_fn in fail_fns:
                fobj = next(f for f in funcs if f["name"] == target_fn)
                exact_note = next((e["text"] for e in entries if e["id"] == target_fn), "")
                iso = repair_trial.prompt(fobj["issue"], [fobj], {target_fn: work_state[target_fn]}, [(target_fn, exact_note)]) + "\n" + lean_hint
                sub_best_expr = work_state[target_fn]
                sub_best_bad = len([b for b in repair_trial.failures(funcs, work_state) if b.startswith(target_fn + ".")])
                last_diag = ""
                for k in range(4):
                    msg = iso if not last_diag else iso + f"\n{last_diag} Replace ONLY the return expression (no def, no return keyword)."
                    r = call_ollama(model, [{"role": "user", "content": msg}], repair_trial.FORMAT, num_predict=112, temperature=0.0 if k == 0 else 0.45, seed=700 + k)
                    cum.update(inputs=r["inputs"], outputs=r["outputs"], calls=1, ms=r["ms"])
                    try:
                        ed = json.loads(r["content"])
                        expr = ed["expression"].strip()
                        if not syntax_ok(expr):
                            last_diag = "Invalid expression syntax (no def, no return)."
                            continue
                        trial_state = {**work_state, target_fn: expr}
                        fn_bad = [b for b in repair_trial.failures(funcs, trial_state) if b.startswith(target_fn + ".")]
                        if len(fn_bad) < sub_best_bad:
                            sub_best_bad = len(fn_bad)
                            sub_best_expr = expr
                        if not fn_bad:
                            break
                        idx_s = fn_bad[0].rsplit(".", 1)[1]
                        x, exp = fobj["checks"][int(idx_s)]
                        last_diag = f"Failed: {target_fn}({x}) must return {exp!r}."
                    except Exception:
                        last_diag = "Invalid JSON or disallowed syntax (no def, no return, no calls)."
                work_state[target_fn] = sub_best_expr
            ev5 = eval_multi(funcs, base, {"__cand__": work_state})
            track(5, ev5)
            return ev5

        lrt.progressive_run(
            5,
            propose,
            lambda ev_obj: True if ev_obj["dev_pass"] else (ev_obj["diag"] or "Failed tests"),
            score=lambda ev_obj: ev_obj["dev_score"],
            escalate=escalate_fn,
            decompose=decompose_fn,
            samples=4,
            strict_format="repair_trial_json",
        )
        last_snap = None
        for lvl in range(1, 6):
            if lvl in snapshots:
                last_snap = snapshots[lvl]
            ev_obj, u = last_snap
            c = prog[lvl]
            c["total"] += 1; c["dev_pass"] += int(ev_obj["dev_pass"]); c["pass"] += int(ev_obj["heldout_pass"])
            c["invalid"] += int(ev_obj["status"] in ("invalid", "incomplete")); c["regs"] += int(bool(ev_obj["regs"]))
            c["inputs"] += u["inputs"]; c["outputs"] += u["outputs"]; c["calls"] += u["calls"]; c["ms"] += u["ms"]

    return prog


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen3:1.7b", "gemma3:4b", "mistral:7b-instruct", "cogito:8b"])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    results = {}
    with TemporaryDirectory() as td:
        tmp = Path(td)
        for i, model in enumerate(args.models):
            t0 = time.monotonic()
            print(f"\n=== Benchmarking {model} ===", flush=True)
            w = call_ollama(model, [{"role": "user", "content": "OK"}], "", num_predict=4)
            print(f"  Warmup: {w['ms']}ms", flush=True)
            ddir = tmp / f"d{i}"; ddir.mkdir()
            edir = tmp / f"e{i}"; edir.mkdir()
            leg_d, prog_d = run_suite_d_unseen_single(model, ddir)
            print(f"  Suite D (12 unseen single-bug) done ({round(time.monotonic()-t0, 1)}s)", flush=True)
            prog_e = run_suite_e_unseen_multifile(model, edir)
            print(f"  Suite E (8 unseen 2-bug multi-file) done ({round(time.monotonic()-t0, 1)}s)", flush=True)
            results[model] = {
                "suite_d_legacy": {str(k): dict(v) for k, v in leg_d.items()},
                "suite_d_progressive": {str(k): dict(v) for k, v in prog_d.items()},
                "suite_e_progressive": {str(k): dict(v) for k, v in prog_e.items()},
                "elapsed_s": round(time.monotonic() - t0, 1),
            }
            args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")

    for model, r in results.items():
        print(f"\n================ {model} ({r['elapsed_s']}s) ================")
        for label, key in [
            ("Suite D (12 unseen single-bug, held-out) - Legacy L1-L5", "suite_d_legacy"),
            ("Suite D (12 unseen single-bug, held-out) - Progressive L1-L5", "suite_d_progressive"),
            ("Suite E (8 unseen 2-bug multi-file, held-out) - Progressive L1-L5", "suite_e_progressive"),
        ]:
            print(f"\n{label}:")
            for lvl in range(1, 6):
                d = r[key][str(lvl)]
                print(
                    f"  L{lvl}: pass={d.get('pass',0):2d}/{d.get('total',0):2d} "
                    f"(dev={d.get('dev_pass',0):2d}) inv={d.get('invalid',0):2d} "
                    f"regs={d.get('regs',0):2d} calls={d.get('calls',0):2d} "
                    f"in={d.get('inputs',0):6d} out={d.get('outputs',0):4d}"
                )


if __name__ == "__main__":
    main()
