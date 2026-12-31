"""Install optional project guidance and selected StarLotus packs from a trusted checkout."""
from __future__ import annotations

import argparse
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from installer import parts
from installer.lib import assistance

BASE = ("constitution", "guards", "marm")
SETUPS = {"essentials": BASE,
          "advanced": (*BASE, "verified-execution", "execution-efficiency", "change-preview", "project-review")}
from starlotus_adapter.packs import MODES, PackControls

# Detection is advisory. Never run discovered applications or read their secrets.
HOSTS = {
    "codex": ("codex", ".codex"),
    "claude-code": ("claude", ".claude"),
    "cursor": ("cursor", ".cursor"),
    "opencode": ("opencode", ".config/opencode"),
    "pi": ("pi", ".pi/agent"),
    "hermes": ("hermes", ".hermes"),
    "antigravity": ("antigravity", ".gemini/antigravity"),
    "moa": ("moa", ".moa"),
}
TARGETS = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "STARLOTUS.md"}
BEGIN = "<!-- StarLotus managed guidance -->"
END = "<!-- End StarLotus managed guidance -->"
NEED_HOST = {"execution-inspector", "learning-hooks", "profile-manager", "session-continuity", "execution-providers", "memoryweaver", "memory-digest", "guards", "worker-transport", "messaging",
             "n8n", "maintenance", "prime-omp", "recipe-miner", "practice-loop", "adaptive-communication"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def checked(path):
    """Reject linked or redirected components on both platforms, even dangling links."""
    for node in (path, *path.parents):
        try:
            info = node.lstat()
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f"Linked path blocked: {node}")
    return path


def contents(path):
    checked(path)
    if not path.exists():
        return None
    require(path.is_file() and path.stat().st_nlink == 1, f"Expected a regular private file: {path}")
    return path.read_bytes()


def replace(path, before, after):
    require(contents(path) == before, f"File changed during installation: {path}")
    if before == after:
        return
    if after is None:
        path.unlink()
        return
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".starlotus-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(after)
        if before is not None:
            shutil.copymode(path, tmp)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def detect(project):
    def available(path, *, file=False):
        # Unreadable optional markers say nothing about a different requested host.
        try:
            return path.is_file() if file else path.is_dir()
        except OSError:
            return False

    found = sorted(name for name, (cmd, marker) in HOSTS.items()
                   if shutil.which(cmd) or available(Path.home() / marker)
                   or available(project / marker) or available(project / ("." + cmd))
                   or (name == "claude-code" and available(project / "CLAUDE.md", file=True)))
    return found or (["agents"] if available(project / "AGENTS.md", file=True) else [])


def destinations(hosts, project):
    targets = {}
    for name in hosts:
        if name == "claude-code":
            file = "CLAUDE.md"
        elif name in ("moa", "generic"):
            file = "STARLOTUS.md"
        elif name == "codex" and contents(project / "AGENTS.override.md"):
            file = "AGENTS.override.md"
        else:
            file = "AGENTS.md"
        targets.setdefault(file, []).append(name)
    return targets


def block(rows, hosts, modes, level=None):
    """One shared project file cannot express conflicting settings. Honor the quietest choice."""
    prefs = [PackControls(h) for h in hosts]
    levels = ("off", "watch", "auto", "on")
    effective = {}
    for row in rows:
        key = row["id"]
        saved = [p.effective(key) for p in prefs]
        values = [value for value, source in saved if source != "default"]
        if key in modes:
            values.append(modes[key])
        effective[key] = min(values, key=levels.index) if values else "auto"
    if "performance-runtime" in effective and effective["verified-execution"] in ("watch", "off"):
        effective["performance-runtime"] = min(effective["performance-runtime"],
                                               effective["verified-execution"], key=levels.index)
    if "knowledge-graph" in effective and effective["marm"] in ("watch", "off"):
        effective["knowledge-graph"] = min(effective["knowledge-graph"], effective["marm"],
                                           key=levels.index)
    lines = [BEGIN, "## StarLotus project rules",
             "Keep project requirements, explicit user choices and safety checks in force.",
             "Apply auto rules when relevant and on rules on every eligible turn.",
             "For watch report only the matching rule ID. Ignore off rules.",
             "These are guidelines. Never assume services or hooks are connected.",
             "Do not start services, send messages or change permissions based on these rules."]
    for key, mode in effective.items():
        if mode != "off":
            lines.append(f"- {key} [{mode}] {parts.pack_rule(key)}")
    if level == "auto":
        lines.append("Use Auto task guidance when supplied. Follow its reply budget and style within project rules.")
    elif level:
        i = int(level) - 1
        reply, _, hint, brief = assistance.PROFILES[i]
        lines.append(f"Without task guidance, default to {assistance.NAMES[i]}. "
                     f"{brief} Allow {reply} reply tokens unless overridden.")
        clients = ["generic" if host == "agents" else host for host in hosts]
        policy = assistance.runtime().preferences(brief, i + 1, clients, [effective], "auto", False,
                                                  level_profile=True)
        if policy["auto_style"]:
            lines.append("Only for automatic replies without other style instructions. " + hint)
    code = digest(encoded(effective))[:12]
    lines.append(f"If asked for the StarLotus guidance check, report {code} and the active rule IDs.")
    return "\n".join([*lines, END]), effective


def render(raw, old, new):
    text = (raw or b"").decode("utf-8")
    if old:
        require(text.count(BEGIN) == text.count(END) == 1 and text.count(old["text"]) == 1,
                "Managed instructions changed. Preserve edits and resolve the conflict first.")
        prefix, suffix = text.split(old["text"])
        text = prefix + suffix
    require(BEGIN not in text and END not in text, "Unowned StarLotus markers. Review the existing file.")
    if new is None:
        return None if not text and old["created"] else text.encode()
    new["created"] = old["created"] if old else raw is None
    if text:
        newline = "\r\n" if "\r\n" in text else "\n"
        new["text"] = newline * 2 + new["text"].replace("\n", newline) + newline
    else:
        new["text"] += "\n"
    return (text + new["text"]).encode()


def kit(action, *args):
    result = subprocess.run([sys.executable, "-B", str(ROOT / "installer/kit.py"), action, *map(str, args)],
                            cwd=ROOT, capture_output=True, text=True, timeout=600,
                            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    report = json.loads(result.stdout)
    require(result.returncode == 0 and report["status"] == "PASS",
            f"Core {action} failed: " + str(report["checks"][-1])[:400])


def verify_files(store, state):
    if state["files"]:
        folder = store / "packs" / state["pack_id"]
        for name, expected in state["files"].items():
            path = folder / name
            require(path.is_relative_to(folder) and ".." not in path.parts and "\\" not in name and ":" not in name,
                    "Unsafe receipt path")
            data = contents(path)
            require(data is not None and digest(data) == expected, f"Pack verification failed: {name}")
    if state["core"]:
        target = checked(store / "core")
        kit("doctor", "--target", target)
        kit("verify", "--target", target)
        for host in state["hosts"]:
            if host in HOSTS:
                data = contents(target / "connections" / f"{host}.json")
                require(data and json.loads(data)["harness"] == host, f"Missing descriptor for {host}")
                kit("verify", "--target", target, "--harness", host)


def stage(store, state, files):
    if files:
        folder = checked(store / "packs" / state["pack_id"])
        if not folder.exists():
            folder.parent.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=folder.parent) as tmp:
                for name, data in files.items():
                    dest = Path(tmp) / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
                os.rename(tmp, folder)
    if state["core"]:
        target = checked(store / "core")
        if not target.exists():
            kit("install", "--target", target, "--data-dir", checked(store / "data"),
                "--harness", "generic", "--apply", "--yes")
        else:
            kit("doctor", "--target", target)
        for host in state["hosts"]:
            if host in HOSTS and contents(target / "connections" / f"{host}.json") is None:
                kit("connect", "--target", target, "--harness", host, "--apply", "--yes")
    verify_files(store, state)


def empty():
    return dict(roots=[], hosts=[], modes={}, targets={}, core=False, files={}, pack_id="")


def validate(state):
    require(state.get("setup") in (None, *SETUPS) and
            state.get("level") in (None, "auto", "1", "2", "3", "4", "5") and
            set(state) - {"setup", "level"} == set(empty()) and set(state["targets"]) <= TARGETS and
            set(state["hosts"]) <= set(HOSTS) | {"generic", "agents"} and
            set(state["modes"].values()) <= set(MODES) and
            (not state["files"] or state["pack_id"] == digest(encoded(state["files"]))),
            "Invalid installation receipt")
    for record in state["targets"].values():
        require(record["text"].strip().startswith(BEGIN) and record["text"].strip().endswith(END),
                "Invalid guidance receipt")
    return state


def plan(args, catalog, previous, detected, project):
    if args.detach:
        return empty(), {}
    requested = list(args.part)
    if args.setup:
        requested.extend(SETUPS[args.setup])
    for profile in args.profile:
        require(profile in catalog["profiles"], f"Unknown profile: {profile}")
        requested.extend(catalog["profiles"][profile])
    if args.all:
        requested = [p["id"] for p in catalog["parts"] if p["pack_files"]]
    roots = set() if args.only else set(previous["roots"])
    modes = dict(previous["modes"])
    if args.remove:
        require(requested and set(requested) <= roots, "Remove an installed root part or profile.")
        roots.difference_update(requested)
    elif args.mode:
        require(requested, "Select installed parts or profiles to change.")
        keys = {p["id"] for p in parts.select(catalog, requested)} if args.profile else set(requested)
        require(keys <= {p["id"] for p in parts.select(catalog, roots)}, "Choose installed parts.")
        for key in keys:
            if args.mode == "reset":
                modes.pop(key, None)
            else:
                modes[key] = args.mode
    else:
        roots.update(requested)
    rows = parts.select(catalog, sorted(roots)) if roots else []
    core = args.all or (previous["core"] and not args.only)
    if not rows and not core:
        return empty(), {}
    hosts = sorted(set(args.harness or previous["hosts"] or detected or ["generic"]))
    files = parts.assemble(ROOT, catalog, rows) if rows else {}
    hashes = {name: digest(data) for name, data in files.items()}
    level = None if args.no_level else args.level or previous.get("level")
    targets = {}
    if rows:
        for name, group in destinations(hosts, project).items():
            text, effective = block(rows, group, modes, level)
            targets[name] = dict(text=text, modes=effective)
    # Preserve the original receipt shape for legacy projects until they opt in.
    state = dict(roots=sorted(roots), hosts=hosts, modes={k: v for k, v in modes.items()
                if any(p["id"] == k for p in rows)}, targets=targets, core=core, files=hashes,
                pack_id=digest(encoded(hashes)) if hashes else "")
    if args.setup or previous.get("setup"):
        state["setup"] = ("essentials" if roots == set(BASE) and not core else "advanced")
    if level:
        state["level"] = level
    return state, files


def apply_changes(project, store, receipt, before, after, changes):
    # Keep a private recovery copy outside the repository before any project writes.
    backup = store / ("backup-" + uuid.uuid4().hex + ".json")
    snapshot = {name: None if old is None else base64.b64encode(old).decode()
                for name, (old, _) in changes.items()}
    replace(backup, None, encoded({"original": snapshot, "previous": json.loads(before) if before else None}))
    written = []
    try:
        for name, (old, new) in changes.items():
            if new != old:
                replace(project / name, old, new)
                written.append(name)
        for name, (_, new) in changes.items():
            require(contents(project / name) == new, f"Read-back check failed: {name}")
        replace(receipt, before, after)
    except Exception:
        for name in reversed(written):
            old, new = changes[name]
            replace(project / name, new, old)
        raise
    return str(backup)


PROBES = {
    "execution-inspector": "modules/execution-inspector/inspector.py",
    "performance-runtime": "modules/performance-runtime/runtime.py",
    "project-extensions": "modules/project-extensions/extensions.py",
    "learning-hooks": "modules/learning-hooks/lessons.py",
    "profile-manager": "modules/profile-manager/profiles.py",
    "session-continuity": "modules/session-continuity/continuity.py",
    "execution-providers": "modules/execution-providers/providers.py",
    "project-review": "modules/project-review/desk.py",
    "verified-execution": "modules/verified-execution/worker.py",
    "marm": "modules/marm/connect.py",
    "knowledge-graph": "modules/knowledge-graph/graph.py",
    "topology": "modules/topology/operations.py",
    "live-operations": "modules/live-operations/monitor.py",
    "change-preview": "modules/change-preview/preview.py",
    "execution-efficiency": "modules/execution-efficiency/efficiency.py",
}


def integration_checks(state, catalog, project, observed):
    """Run trusted reference bytes only. Never execute from the project or receipt."""
    from datetime import datetime, timezone
    import time

    hosts, probes = {}, {}
    entries = {p["id"]: p for p in catalog["parts"]}
    files = state["files"]
    for host in state["hosts"]:
        name = next(iter(destinations([host], project)))
        target = state["targets"].get(name)
        if not target:
            continue
        modes = target["modes"]
        code = digest(encoded(modes))[:12]
        confirmed = host in observed
        if confirmed:
            require(observed[host] == code, "Guidance code mismatch for " + host)
        rows = {}
        for part, mode in modes.items():
            require(part in entries and mode in MODES, "Unknown pack or mode")
            enabled = mode in ("auto", "on")
            result = "files" if enabled else "skipped"
            if enabled and part in PROBES:
                script = PROBES[part]
                payload = [name for row in parts.select(catalog, [part])
                           for name in row["pack_files"]]
                if not all(files.get(f) == catalog["sha256"][f] for f in payload):
                    result = "different version"
                elif part not in probes:
                    for f in payload:
                        require(digest(parts.read_file(ROOT, f)) == catalog["sha256"][f],
                                "Untrusted probe source " + f)
                    start = time.monotonic()
                    test = subprocess.run([sys.executable, "-I", "-B", str(ROOT / script), "--self-test"],
                                          cwd=ROOT, capture_output=True, timeout=30)
                    require(test.returncode == 0, "Offline self-test failed for " + part)
                    probes[part] = {"ms": round((time.monotonic()-start)*1000)}
                if part in probes:
                    result = "self-test passed"
            connection = ("disabled" if mode == "off" else "observe only" if mode == "watch"
                          else "host required" if part in NEED_HOST else
                          "guidance observed" if confirmed else "unconfirmed")
            rows[part] = dict(mode=mode, result=result, connection=connection)
        hosts[host] = dict(file=name, guidance_observed=confirmed, parts=rows)
    require(set(observed) <= set(hosts), "Unknown observation host")
    return dict(scope="local", time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                probes=probes, hosts=hosts)


def execute(args, project, store):
    catalog = parts.catalog()
    receipt = store / "project.json"
    before = contents(receipt)
    info = json.loads(before) if before is not None else {"current": empty(), "previous": None}
    current = validate(info["current"])
    detected = detect(project)
    if args.refresh:
        require(current["roots"] or current["core"], "No selection to refresh.")
    if args.status or args.verify:
        require(before is not None, "No project installation. Preview --all or select a profile.")
        state, files = current, {}
    elif args.rollback:
        require(info["previous"] is not None, "No previous selection to restore.")
        state, files = validate(info["previous"]), {}
    else:
        state, files = plan(args, catalog, current, detected, project)
    changes = {}
    for name in sorted(set(current["targets"]) | set(state["targets"])):
        old = current["targets"].get(name)
        new = state["targets"].get(name)
        raw = contents(project / name)
        if args.status or args.verify:
            render(raw, old, None)  # validate the owned text without changing it
            continue
        if args.rollback and new:
            new["text"] = new["text"].strip().replace("\r\n", "\n")
        changes[name] = raw, render(raw, old, new)
    if args.verify:
        verify_files(store, state)
    keys = {k for item in state["targets"].values() for k in item["modes"]}
    report = dict(platform=platform.system(), python=platform.python_version(), project=str(project),
                  detected=detected, hosts=state["hosts"], selected=state["roots"],
                  core=str(store / "core") if state["core"] else None,
                  pack_folder=str(store / "packs" / state["pack_id"]) if state["files"] else None,
                  guidance={name: item["modes"] for name, item in state["targets"].items()},
                  manual_attach=[h for h in state["hosts"] if h in ("generic", "moa")],
                  separate_runtime=sorted(keys & NEED_HOST),
                  other_components={p["id"]: p["delivery"] for p in catalog["parts"] if not p["pack_files"]},
                  changed_files=[name for name, (a, b) in changes.items() if a != b],
                  guidance_check={k: digest(encoded(v["modes"]))[:12] for k, v in state["targets"].items()},
                  live_host="unverified")
    if state.get("setup"):
        report["setup"] = state["setup"]
        report["additional_packs"] = sorted(keys - set(SETUPS[state["setup"]]))
        report["preview_packs"] = sorted(keys - set(SETUPS["advanced"]))
    if state.get("level"):
        report["level"] = state["level"]
    if args.verify:
        observations = {}
        for item in args.observed:
            host, sep, code = item.partition("=")
            require(sep and host not in observations, "Use one HOST=CODE per harness")
            observations[host] = code
        report["integration_checks"] = integration_checks(state, catalog, project, observations)
    if args.status or args.verify:
        return dict(report, status="PASS", checked="instructions, files and selected core" if args.verify
                    else "instruction blocks only")
    if not args.apply:
        return dict(report, status="DRY-RUN", preview={k: v["text"] for k, v in state["targets"].items()},
                    next_step="Review the selection and files. Repeat with --apply --yes to install.")
    if args.rollback or state == current:
        verify_files(store, state)
    else:
        stage(store, state, files)
    report["integration_checks"] = integration_checks(state, catalog, project, {})
    if state == current and not report["changed_files"]:
        return dict(report, status="PASS", result="unchanged")
    after = encoded({"current": state, "previous": current})
    backup = apply_changes(project, store, receipt, before, after, changes)
    return dict(report, status="PASS", backup=backup,
                next_step="Start a fresh project session. Verify guidance in the host before relying on it.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Existing project outside the kit")
    parser.add_argument("--harness", action="append", choices=[*HOSTS, "generic", "agents"])
    parser.add_argument("--part", action="append", default=[], help="One file pack ID, repeat as needed")
    parser.add_argument("--profile", action="append", default=[], help="One profile, repeat as needed")
    parser.add_argument("--setup", choices=SETUPS, help="Select a supported starting set. Preview before applying.")
    assistance.task_options(parser)
    parser.add_argument("--no-level", action="store_true", help="Clear the optional project level")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--assist", action="store_true", help="Preview guidance and reply budget for a task on stdin (saved level or Auto)")
    for name in ("all", "status", "verify", "remove", "detach", "rollback", "refresh", "only"):
        action.add_argument("--" + name, action="store_true")
    parser.add_argument("--observed", action="append", default=[], metavar="HOST=CODE",
                        help="Compare a host-reported guidance code during verification")
    action.add_argument("--mode", choices=[*MODES, "reset"])
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)
    try:
        require(sys.version_info >= (3, 11), "Python 3.11 or later required.")
        require(not args.observed or args.verify, "Observed codes require --verify")
        require(not args.no_level or (args.setup and not args.level), "Use --no-level with a setup only.")
        if args.assist:
            require(not (args.setup or args.part or args.profile or args.harness or args.apply or args.yes),
                    "Task guidance is read-only. Do not mix it with installation.")
        else:
            require(not (args.assessment or args.model or args.level_profile or args.skills or args.code_index or args.index_project
                         or args.source_root or args.client or args.guides or args.reply_style != "auto")
                    and (args.window, args.used, args.reply) == (4096, 0, None),
                    "Use context and model options with --assist.")
            require(not args.level or args.setup, "Select --setup to save an optional level.")
            require(not args.setup or not (args.status or args.verify or args.remove or args.mode
                    or args.detach or args.rollback or args.all or args.refresh),
                    "Do not combine --setup with another action.")
            require(args.setup != "essentials" or not (args.part or args.profile),
                    "Use Advanced for optional packs.")
        only = args.status or args.verify or args.detach or args.rollback
        require(args.apply == args.yes and not (args.apply and (args.verify or args.status)),
                "Use both --apply and --yes for writes. Status and verify are read-only.")
        require(not (only and args.harness), "Do not mix harness selection with this action.")
        choice = args.part or args.profile or args.setup
        require(not (choice and (only or args.all or args.refresh)), "Choose one installation scope.")
        require(only or choice or args.all or args.refresh or args.assist,
                "Select --setup essentials or --setup advanced, or a specific pack.")
        project = checked(args.project.expanduser().absolute()).resolve(strict=True)
        require(project.is_dir() and project.parent != project and project != Path.home().resolve() and
                not project.is_relative_to(ROOT) and not ROOT.is_relative_to(project),
                "Choose a project directory separate from the source kit and home root.")
        key = digest(os.fsencode(os.path.normcase(str(project))))
        store = checked(Path.home() / ".starlotus" / "projects" / key)
        require(not store.is_relative_to(project) and not project.is_relative_to(store),
                "Keep the private installation outside the project.")
        if args.assist:
            raw = contents(store / "project.json")
            require(raw is not None, "Preview and install a setup first.")
            state = validate(json.loads(raw)["current"])
            require(state["targets"], "No active project guidance.")
            for name, target in state["targets"].items():
                render(contents(project / name), target, None)
            args.active_clients = ["generic" if h == "agents" else h for h in state["hosts"]]
            args.project_modes = [t["modes"] for t in state["targets"].values()]
            result = assistance.read_task(args, state.get("level", "auto"))
            print(json.dumps(dict(result, setup=state.get("setup", "custom")), indent=2))
            return 0
        if args.apply:
            store.mkdir(mode=0o700, parents=True, exist_ok=True)
            lock = store / "install.lock"
            lock.touch(exist_ok=False)
            try:
                result = execute(args, project, store)
            finally:
                lock.unlink()
        else:
            result = execute(args, project, store)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, AttributeError, http.client.HTTPException,
            IndexError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "BLOCKED", "next_step": str(exc)}))
        return 2


if __name__ == "__main__":
    if sys.argv[1:2] in (["native"], ["connect"]):
        raise SystemExit(subprocess.call([sys.executable, "-B", str(Path(__file__).with_name("kit.py")),
                                          *sys.argv[1:]]))
    raise SystemExit(main())
