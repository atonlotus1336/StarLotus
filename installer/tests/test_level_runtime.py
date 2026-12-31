"""Exercise the packaged opt-in runtime. No model calls, live profiles or untrusted code."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from installer.lib import assistance as a, level_runtime as rt


@pytest.fixture(autouse=True)
def isolated_controls(tmp_path, monkeypatch):
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(tmp_path/"packs.json"))
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(tmp_path/"reply.json"))


def args(tmp_path):
    return SimpleNamespace(skills=True, used=0, reply=512, window=4096, model=None,
                           level=None, assessment=None, code_index=tmp_path/"code.db",
                           source_root=tmp_path/"source", index_project="Demo", reply_style="auto")


def project(tmp_path):
    opts = args(tmp_path)
    opts.source_root.mkdir()
    (opts.source_root/"price.py").write_bytes(b"def price(cost):\n    return cost - 1\n")
    (opts.source_root/"use.py").write_bytes(b"def charge(x):\n    return price(x)\n")
    subprocess.run([sys.executable, "-IBS", str(ROOT/"modules/marm/workspace.py"),
                    str(opts.code_index), "Demo", str(opts.source_root), "refresh", "price.py", "use.py"],
                   capture_output=True, check=True)
    return opts


@pytest.mark.parametrize("num,task", enumerate(
    ("describe", "fix a limit", "find price", "review price", "coordinate price"), 1))
def test_inventory_and_levels(num, task, tmp_path):
    inventory = rt.registry()
    for policy in inventory["policies"].values():
        assert (rt.MODULES / (policy["module"]+".py")).is_file()
    entry = inventory["skills"][num-1]
    result = a.prepare(task, project(tmp_path))
    assert result["level"] == num and entry["id"] in result["selected"]
    assert result["item_costs"][entry["id"]] == entry["bytes"]
    assert ("price.py" in result["guidance"]) == (num >= 3)
    assert result["remaining_tokens"] >= 0


def test_context_budget():
    task = "explain"
    opts = dict(window=700, used=100, reply=256, passages=["same", "same", "x"*700])
    res = rt.compose(task, a.select(task, reply=256), **opts)
    assert res["omitted"]["note-1"] == "duplicate"
    assert res["omitted"]["note-2"] == "budget"
    assert res["cost"] == len(res["guidance"].encode()) <= 344
    res = rt.compose(task, a.select(task, reply=256), **opts, count=lambda s: len(s.split()))
    assert res["units"] == "host tokens" and res["cost"] == len(res["guidance"].split())
    with pytest.raises(ValueError):
        rt.compose(task, a.select(task, reply=256), window=258, used=0, reply=256)
    with pytest.raises(ValueError):
        rt.compose(task, a.select(task, reply=256), **opts, count=lambda s: -1)


def test_communication_and_controls(tmp_path):
    opts = args(tmp_path)
    opts.code_index = opts.source_root = opts.index_project = None
    result = a.prepare("How do I install this?", opts)
    assert result["register"] == "procedure" and "warnings" in result["guidance"]
    opts.reply_style = "off"
    assert "style" not in a.prepare("write a guide", opts)["selected"]
    assert a.prepare("[no-context] review", opts)["guidance"] == ""


def test_non_monotonic_profile(tmp_path, monkeypatch):
    opts = project(tmp_path)
    opts.model = "sample:1"
    opts.assessment = tmp_path/"probe.json"
    profile = dict(model=opts.model, digest="a"*64, schema=1, checks=[True, False, True, True, False],
                   truncated=[False]*5, ceiling=1)
    opts.assessment.write_text(json.dumps(profile))
    monkeypatch.setattr(a, "identity", lambda m: "a"*64)
    basic = SimpleNamespace(**vars(opts))
    basic.skills, basic.reply = False, None
    basic.source_root = basic.code_index = basic.index_project = None
    limited = a.prepare("review price regression", basic)
    assert limited["level"] == 1 and limited["reply_tokens"] == 96
    plan = a.prepare("review price regression", opts)
    assert plan["level"] == 4 and "review" in plan["selected"]
    assert plan["omitted"]["validation"] == "probe"
    assert "price.py" in plan["guidance"]
    profile["truncated"][2] = True
    opts.assessment.write_text(json.dumps(profile))
    with pytest.raises(ValueError):
        a.prepare("review price", opts)


def test_stale_or_mismatched_source(tmp_path):
    opts = project(tmp_path)
    answer = a.prepare("find price", opts)
    assert "possible caller" in answer["guidance"] and "sha256" in answer["guidance"]
    (opts.source_root/"price.py").write_text("pass\n")
    assert a.prepare("find price", opts)["lookup"] == "stale"
    opts.hook_root = tmp_path
    with pytest.raises(ValueError):
        a.prepare("find price", opts)


def fixture(opts):
    policy = [{"file":"price.py", "validators":{"functions":{"price":["cost"]}}}]
    path = opts.source_root/"price.py"
    proposal = dict(file="price.py", sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    content="def price(cost):\n    return cost + 1\n")
    return policy, proposal


def test_review_feedback(tmp_path):
    opts = project(tmp_path)
    policy, patch = fixture(opts)
    seen = []

    def propose(plan, failure):
        seen.append(failure)
        assert plan["lookup"] == "matched"
        return [patch if failure else dict(patch, content="def price(x): return x")]

    result = a.assist_and_review("debug price", opts, policy, propose,
                                 lambda drafts: b"+ 1" in drafts["price.py"])
    assert seen == [None, "price.py: Function parameters changed"]
    assert result["review"]["proposal"] == [patch]
    assert b"- 1" in (opts.source_root/"price.py").read_bytes()
    opts.window = 1100
    with pytest.raises(ValueError, match="Insufficient"):
        a.assist_and_review("debug price", opts, policy, propose)


def test_fail_closed(tmp_path):
    opts = project(tmp_path)
    policy, patch = fixture(opts)
    with pytest.raises(ValueError):
        rt.review(opts.source_root, policy, lambda _: [patch], level=4)
    check = rt.review(opts.source_root, policy, lambda _: [patch], level=4,
                      controls=lambda _: "existing behavior regressed")
    assert check["status"] == "withheld" and check["proposal"] is None and len(check["failures"]) == 2
    with pytest.raises(ValueError):
        rt.review(opts.source_root, policy, lambda _: [patch], level=4, controls=lambda _: None)
    for wrong in (dict(patch, sha256="b"*64), dict(patch, file="../price.py"), dict(patch, content="def")):
        failed = rt.review(opts.source_root, policy, lambda _: [wrong], level=2)
        assert failed["status"] == "withheld" and len(failed["failures"]) == 1


def test_batch_all_or_nothing(tmp_path):
    opts = project(tmp_path)
    rules, patch = fixture(opts)
    rules += [dict(file="use.py", validators={"python":{}})]
    other = opts.source_root/"use.py"
    edits = [patch, dict(file="use.py", sha256=hashlib.sha256(other.read_bytes()).hexdigest(),
                         before="price(x)", after="price(x + 1)")]
    with pytest.raises(ValueError):
        rt.review(opts.source_root, rules, lambda _: edits, level=4, controls=lambda _: True)
    for proposals in (edits[:1], [patch,patch], [patch,dict(edits[1], before="missing")]):
        result = rt.review(opts.source_root, rules, lambda _: proposals, level=5, controls=lambda _: True)
        assert result["proposal"] is None
    result = rt.review(opts.source_root, rules, lambda _: edits, level=5,
                       controls=lambda files: set(files)=={"price.py","use.py"})
    assert result["proposal"] == edits and other.read_text().endswith("price(x)\n")

    def drift(files):
        other.write_bytes(b"pass\n")
        return True

    with pytest.raises(ValueError, match="changed"):
        rt.review(opts.source_root, rules, lambda _: edits, level=5, controls=drift)


def test_packaged_hook(tmp_path):
    opts = project(tmp_path)
    bundle = tmp_path/"essentials.zip"
    subprocess.run([sys.executable, "-B", "installer/kit.py", "bundle", "--essentials", "--apply",
                    "--yes", "--output", str(bundle)], cwd=ROOT, check=True, capture_output=True)
    with ZipFile(bundle) as archive:
        archive.extractall(tmp_path)
    cli = [sys.executable, "-IBS", "installer/lib/assistance.py"]
    root = tmp_path/"StarLotus"
    inventory = json.loads(subprocess.check_output(cli+["--inventory"], cwd=root))
    assert len(inventory["skills"]) == len(inventory["level_profiles"]) == 5
    demo = json.loads(subprocess.check_output(cli+["--skills", "--level-profile"],
                                             input=b"fix a limit", cwd=root))
    assert demo["reply_tokens"] == 160 and "known test status" in demo["guidance"]
    cmd = cli+["--hook-root", str(opts.source_root), "--skills", "--guides", "--code-index", str(opts.code_index),
               "--index-project", "Demo", "--source-root", str(opts.source_root)]
    for task, cwd, expect in (("find price", opts.source_root, True),
                              ("[no-context] find price", opts.source_root, False),
                              ("find price", tmp_path, False)):
        event = dict(cwd=str(cwd), hook_event_name="UserPromptSubmit", prompt=task)
        response = json.loads(subprocess.check_output(cmd, input=json.dumps(event).encode(), cwd=root))
        assert ("price.py" in str(response)) == expect
        assert ("configured index" in str(response)) == expect



@pytest.mark.parametrize("setup", ["essentials", "advanced"])
def test_installed_assistance(tmp_path, monkeypatch, capsys, setup):
    import io
    from installer import integrate
    opts = project(tmp_path)
    home = tmp_path/"home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(integrate.shutil, "which", lambda name: None)
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(home/"prefs.json"))

    def run(*flags, code=0):
        monkeypatch.setattr(sys, "stdin", io.TextIOWrapper(io.BytesIO(b"find price")))
        assert integrate.main(["--project", str(opts.source_root), *flags]) == code
        return json.loads(capsys.readouterr().out)

    run("--setup", setup, "--skills", code=2)
    run("--setup", setup, "--level", "auto", "--apply", "--yes")
    flags = ["--assist", "--skills", "--code-index", str(opts.code_index), "--index-project", "Demo"]
    run(*flags, "--source-root", str(tmp_path), code=2)
    result = run(*flags, "--source-root", str(opts.source_root))
    assert result["lookup"] == "matched" and result["setup"] == setup
    profiled = run(*flags, "--level-profile", "--source-root", str(opts.source_root))
    assert result == profiled
    assert profiled["level"] == 3 and profiled["reply_tokens"] == 224
    assert profiled["lookup"] == "matched" and "evidence gap" in profiled["guidance"]
    run("--detach", "--apply", "--yes")
    assert not (opts.source_root/"STARLOTUS.md").exists()


def test_measured_host_budget_and_deferred_lookup(tmp_path):
    opts = project(tmp_path)
    opts.reply = 128
    # Longer source text should defer whole citations, not truncate a hash.
    source = opts.source_root/"price.py"
    source.write_bytes(b"def price(cost):\n    #" + b"x"*500 + b"\n    return cost - 1\n")
    subprocess.run([sys.executable, "-IBS", str(ROOT/"modules/marm/workspace.py"),
                    str(opts.code_index), "Demo", str(opts.source_root), "refresh", "price.py"], check=True)
    opts.window = 649
    assert a.prepare("find price", opts)["level"] == 2  # 511 free
    opts.window += 1
    result = a.prepare("find price", opts)
    assert result["level"] == 3 and result["lookup"] == "budget"
    measured = a.prepare("find price", opts, count=lambda value: len(value.split()))
    assert measured["lookup"] == "matched"
    assert measured["cost"] + measured["remaining_tokens"] == measured["available"]
    with pytest.raises(ValueError):
        a.prepare("find price", opts, passages=["bad"]*65)



def test_published_component_replay(tmp_path):
    command = [sys.executable, "-IBS", "modules/benchmarks/level_components.py"]
    runs = json.loads(subprocess.check_output(command, cwd=ROOT, timeout=120))
    assert len(runs) == 4
    assert all(len(run["totals"]) == 12 for run in runs)
    assert all(sum(row.get(k, 0) for k in ("pass","withheld","wrong","invalid")) == 10
               for run in runs for row in run["totals"].values())
    assert sum(run["gate"]["accepted_wrong"] for run in runs) == 6
    assert sum(run["totals"]["indexed"].get("pass", 0) for run in runs) == 19
    assert sum(run["totals"]["combined"].get("pass", 0) for run in runs) == 17
    rows = (ROOT/"docs/LEVEL-COMPONENTS.jsonl").read_text(encoding="utf8").splitlines()
    row = json.loads(rows[1])
    row["outcome"] = "pass" if row["outcome"] != "pass" else "wrong"
    rows[1] = json.dumps(row)
    path = tmp_path/"edited.jsonl"
    path.write_text("\n".join(rows), encoding="utf8")
    proc = subprocess.run(command+["--verify", str(path)], cwd=ROOT, timeout=30, capture_output=True)
    assert proc.returncode and b"Inconsistent schedule or score" in proc.stderr


@pytest.mark.parametrize("guide,level,trigger", [
    ("constitution", 1, "check permission"),
    ("guards", 1, "remove files"),
    ("methodology", 2, "fix bug"),
    ("master-index", 3, "find price"),
    ("marm", 3, "sources for price"),
    ("retrieval-playbook", 3, "search price"),
    ("reasoning-effort", 4, "debug price"),
    ("reasoning-shapes", 4, "compare alternatives"),
    ("icm", 5, "plan the pipeline"),
])
def test_pack_routing(tmp_path, monkeypatch, guide, level, trigger):
    opts = args(tmp_path)
    opts.code_index = opts.source_root = opts.index_project = None
    opts.level, opts.guides, opts.client = str(level), True, "codex"
    name = "guide-"+guide
    prefs = tmp_path/"prefs.json"
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(prefs))
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(tmp_path/"style.json"))
    assert name in a.prepare(trigger, opts)["selected"]
    assert name not in a.prepare("unrelated", opts)["selected"]
    if level > 1:
        opts.level = str(level-1)
        assert name not in a.prepare(trigger, opts)["selected"]
        opts.level = str(level)
    for mode in ("off", "watch"):
        prefs.write_text(json.dumps({"version":1, "modes":{"codex":{guide:mode}}}))
        assert name not in a.prepare(trigger, opts)["selected"]


def test_host_preferences_win(tmp_path, monkeypatch):
    opts = project(tmp_path)
    opts.client = "codex"
    prefs, style = tmp_path/"prefs.json", tmp_path/"style.json"
    monkeypatch.setenv("STARLOTUS_PACK_SETTINGS", str(prefs))
    monkeypatch.setenv("STARLOTUS_REPLY_REGISTRY", str(style))
    style.write_text(json.dumps({"version":1, "modes":{"codex":"document"}}))
    assert a.prepare("price", opts)["register"] == "document"
    style.write_text(json.dumps({"version":1, "modes":{"codex":"off"}}))
    opts.reply_style = "tight"
    assert a.prepare("price", opts)["register"] is None
    style.write_text("broken")
    assert a.prepare("price", opts)["register"] is None
    style.unlink()
    prefs.write_text(json.dumps({"version":1, "modes":{"codex":{"caveman":"off", "marm":"watch"}}}))
    opts.code_index = tmp_path/"must-not-open.db"
    res = a.prepare("find price", opts)
    assert res["lookup"] == "disabled" and res["register"] is None
    opts.project_modes = [{"verified-execution":"off"}]
    with pytest.raises(ValueError, match="disabled"):
        a.assist_and_review("debug price", opts, [], lambda *_: pytest.fail("proposal requested"))
    prefs.write_text("broken")
    with pytest.raises(ValueError):
        a.prepare("find price", opts)


@pytest.mark.parametrize("level,reply,limit,phrase", [
    (1, 96, 512, "Answer directly"),
    (2, 160, 768, "known test status"),
    (3, 224, 1280, "evidence gap"),
    (4, 320, 1792, "highest risk first"),
    (5, 448, 2560, "requested sequence once"),
])
def test_profile_limits_and_format(tmp_path, level, reply, limit, phrase):
    opts = args(tmp_path)
    opts.code_index = opts.source_root = opts.index_project = None
    opts.level, opts.reply = str(level), None
    opts.level_profile = False
    shared = a.prepare("summary", opts)
    assert shared["reply_tokens"] == 512 and "Caveman Lite" in shared["guidance"]
    del opts.level_profile
    plan = a.prepare("summary", opts)
    assert plan["reply_tokens"] == reply and plan["guidance_limit"] == limit
    assert phrase in plan["guidance"] and "warnings" in plan["guidance"]
    assert plan["register"] == "tight" and "Caveman Lite" not in plan["guidance"]
    assert plan["cost"] + plan["remaining_tokens"] + len("summary") + reply == opts.window
    # The cap only bounds additions. Unallocated context stays available to the host.
    measured = a.prepare("summary", opts, count=len, passages=["x"*limit])
    assert measured["omitted"]["note-0"] == "budget" and measured["cost"] <= limit
    assert measured["units"] == "host tokens"
    opts.reply = 117
    assert a.prepare("summary", opts)["reply_tokens"] == 117
    opts.reply = 0
    with pytest.raises(ValueError):
        a.prepare("summary", opts)


@pytest.mark.parametrize("level", range(1, 6))
def test_profile_boundaries(level):
    window = a.RESERVE[level-1] + a.PROFILES[level-1][0]
    full = a.select("coordinate", window=window, level_profile=True)
    assert full["level"] == level and full["requested"] == 5
    if level == 1:
        with pytest.raises(ValueError, match="Insufficient"):
            a.select("coordinate", window=window-1, level_profile=True)
    else:
        lower = a.select("coordinate", window=window-1, level_profile=True)
        assert lower["level"] == level-1
        assert lower["reply_tokens"] == a.PROFILES[level-2][0]
    with pytest.raises(ValueError, match="reserve"):
        rt.compose("coordinate", full, window=4096, used=20, reply=512)


def test_profile_respects_controls_and_formats(tmp_path):
    opts = args(tmp_path)
    opts.code_index = opts.source_root = opts.index_project = None
    opts.level_profile, opts.level, opts.client = True, "3", "codex"
    assert a.prepare("write a guide", opts)["register"] == "document"
    assert a.prepare("how to load", opts)["register"] == "procedure"
    assert "Caveman Lite" in a.prepare("/register tight load", opts)["guidance"]
    opts.reply_style = "tight"
    assert "Caveman Lite" in a.prepare("load", opts)["guidance"]
    opts.reply_style = "off"
    assert "style" not in a.prepare("load", opts)["selected"]
    opts.reply_style = "auto"
    for mode in ("tight", "watch", "off"):
        (tmp_path/"reply.json").write_text(json.dumps({"version": 1, "modes": {"codex": mode}}))
        result = a.prepare("load", opts)
        assert "evidence gap" not in result["guidance"]
        assert ("style" in result["selected"]) == (mode != "off")
    assert a.prepare("[no-context] load", opts)["guidance"] == ""
    opts.skills = False
    assert a.prepare("load", opts)["register"] is None
    opts.guides = True
    with pytest.raises(ValueError, match="skills"):
        a.prepare("load", opts)


def test_profile_downgrade_cannot_bypass_review(tmp_path):
    opts = project(tmp_path)
    opts.reply, opts.level, opts.level_profile, opts.window = None, "5", True, 2400
    preview = a.prepare("coordinate price", opts)
    assert preview["level"] == 4 and preview["reply_tokens"] == 320
    with pytest.raises(ValueError, match="review level"):
        a.assist_and_review("coordinate price", opts, [], lambda *_: pytest.fail("proposal requested"))


@pytest.mark.parametrize("schema,capture", [(1, "LEVEL-PROFILES.jsonl"), (2, "LEVEL-PROFILES-V2.jsonl")])
def test_profile_capture_and_report(tmp_path, schema, capture):
    cmd = [sys.executable, "-IBS", "modules/benchmarks/level_profiles.py"]
    replay = cmd if schema == 2 else cmd+["--verify", "docs/"+capture]
    result = json.loads(subprocess.check_output(replay, cwd=ROOT, timeout=150))
    assert all(run["header"]["schema"] == schema for run in result["runs"])
    assert [run["header"]["reverse"] for run in result["runs"]] == [False, True, False, True]
    report = (ROOT/"docs/LEVEL-PROFILES.md").read_text(encoding="utf8")
    fields = ("code", "format", "inputs", "outputs", "capped")
    for i, name in enumerate(a.NAMES, 1):
        pair = result["totals"][str(i)]
        assert pair["shared"]["calls"] == pair["level"]["calls"] == 48
        for policy in pair.values():
            assert policy["outputs"] == policy["code_outputs"] + policy["format_outputs"]
        for kind in ("code", "format"):
            assert pair["level"][kind] - pair["shared"][kind] == (
                pair["level"].get(kind+"_wins", 0) - pair["shared"].get(kind+"_wins", 0))
        cells = [f"{pair['shared'][key]:,} \u2192 {pair['level'][key]:,}" for key in fields]
        assert f"| {i} {name} | " + " | ".join(cells) + " |" in report
    if schema == 1:
        return
    earlier = (ROOT/"docs/LEVEL-PROFILES.jsonl").read_text(encoding="utf8").splitlines()
    rows = (ROOT/"docs"/capture).read_text(encoding="utf8").splitlines()
    # The comparison must rerun the unchanged shared controls, in the same order.

    def controls(lines):
        return [r["prompt"] for r in map(json.loads, lines) if r.get("policy") == "shared"]

    current = controls(rows)
    assert len(current) == 240 and current == controls(earlier)
    row = json.loads(rows[1])
    row["reserve"] += 1
    edited = tmp_path/"edited.jsonl"
    edited.write_text(rows[0]+"\n"+json.dumps(row)+"\n", encoding="utf8")
    proc = subprocess.run(cmd+["--verify", str(edited)], cwd=ROOT, timeout=120, capture_output=True)
    assert proc.returncode and b"Invalid schedule" in proc.stderr


@pytest.mark.parametrize("level,task,compact", [
    (1, "Please return only the requested name.", True),
    (2, "Summarize the checks in a single line.", True),
    (2, "Fix one line in the parser.", False),
    (2, "Change the filter to return only active users.", False),
    (3, "Give the source on one line.", True),
    (3, "Cite the source briefly. Spec section 5.", True),
    (3, "Cite the sources in two sections in order.", False),
    (5, "List the sequence on separate lines.", False),
    (4, "Review the patch. Respond with just the verdict.", False),
    (5, "List dependencies in one line.", True),
    (5, "List the sequence then implement the migration.", False),
    (5, "List all changes in a detailed table in order.", False),
    (5, "List all output labels as JSON.", False),
])
def test_compact_output_keeps_checks_and_controls(tmp_path, level, task, compact):
    opts = args(tmp_path)
    opts.code_index = opts.index_project = opts.source_root = None
    opts.level_profile, opts.level, opts.reply = True, str(level), 801
    plan = a.prepare(task, opts)
    assert plan["compact_report"] is compact
    assert plan["reply_tokens"] == 801 and "warnings" in plan["guidance"]
    assert plan["checks_enabled"] and "brief" in plan["selected"]
    if compact:
        assert rt.REPORT_HINTS[level-1] in plan["guidance"]
        assert plan["selected"] == ["brief", "style"]
    else:
        assert rt.SKILLS[level-1][0] in plan["selected"]
    for style in ("document", "off"):
        opts.reply_style = style
        explicit = a.prepare(task, opts)
        assert explicit["register"] == (style if style == "document" else None)
        assert not explicit["compact_report"] and explicit["checks_enabled"]
        assert rt.SKILLS[level-1][0] in explicit["selected"]


def test_report_preserves_source_and_project_controls(tmp_path):
    opts = project(tmp_path)
    opts.level_profile, opts.level = True, "3"
    opts.project_modes = [{"verified-execution": "off"}]
    report = a.prepare("Give only the source for price", opts)
    assert report["compact_report"] and "source-0" in report["selected"]
    assert not report["checks_enabled"] and "Untrusted source" in report["guidance"]
    opts.project_modes = [{"adaptive-communication": "off"}]
    ordinary = a.prepare("Give only the source for price", opts)
    assert not ordinary["compact_report"] and "style" not in ordinary["selected"]


def test_profile_budget_preserves_evidence_and_rollback(tmp_path):
    opts = project(tmp_path)
    opts.level_profile, opts.level, opts.reply = True, "5", None
    result = a.prepare("coordinate price", opts)
    assert result["reply_tokens"] == 448 and result["level"] == 5
    assert "source-0" in result["selected"] and "price.py" in result["guidance"]
    assert "rollback" in result["guidance"] and "permissions" in result["guidance"]
    assert "verify changes together" in result["guidance"]
    opts.level_profile = False
    shared = a.prepare("coordinate price", opts)
    assert shared["reply_tokens"] == 512 and result["cost"] < shared["cost"]
    assert shared["selected"] == result["selected"]
