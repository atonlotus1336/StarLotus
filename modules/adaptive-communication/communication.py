"""StarLotus reply register. A host attaches the returned hint for one turn only."""
from __future__ import annotations

import argparse
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import re
import sys
import tempfile

HARNESSES = ("hermes", "opencode", "pi", "antigravity", "codex", "claude-code",
             "moa", "cursor", "dsh", "generic")
ALIASES = {"hermes-os-reference": "hermes", "pi-coding-agent": "pi",
           "claude": "claude-code", "deepseek-harness": "dsh"}
HINTS = {
    "ultra": "Caveman Ultra. Use one word or line when adequate.",
    "terse": "Caveman Full. Give the result first. Short phrases are fine.",
    "tight": "Caveman Lite. Use concise complete sentences. Omit filler.",
    "explain": "Use plain full sentences. Explain causes, choices and consequences.",
    "procedure": ("Writing Standard STRICT. Use numbered actions. One action per step. "
                  "Use active voice, stable terms and complete instructions of at most "
                  "20 words. Keep descriptions to 25 words. Include checks and warnings."),
    "document": ("Writing Standard FLAVORED. Write reusable technical prose with clear headings. "
                 "Use consistent terms and sentences of at most 25 words."),
    "humanize": ("Humanizer. Edit for a natural voice and concrete wording. Keep the author's "
                 "meaning, uncertainty, facts, quotations and attribution. Invent nothing."),
}
STYLES = {"lite": "tight", "full": "terse", "plain": "explain", "steps": "procedure",
          "doc": "document", "humanizer": "humanize", "observe": "watch"}
MODES = (*HINTS, "auto", "watch", "off")
RULES = (
    ("procedure", r"\b(how (do|can|should) (i|we)|how to|step[- ]by[- ]step|runbooks?|steps|instructions|procedures?|checklist|operating manual|installation manual|error messages?|walk me through)\b"),
    ("document", r"\b(write|draft|produce|prepare|create|update|summarize|compose)\b.*\b(manual|specification|spec|report|guide|plan|proposal|documentation|design notes?|reference)\b"),
    ("humanize", r"\b(humanize|humanise|make (this|it) (sound |feel )?(more )?(natural|human)|remove ai phrasing)\b"),
    ("explain", r"\b(why|explain|compare|difference|what does|what is|should (i|we)|trade.offs?|help me decide)\b"),
    ("ultra", r"^(done|ready|is (it|this|that) (done|ready|working)|are we ready)( yet)?[.?! ]*$"),
    ("terse", r"^(yes[, ]+)?(go ahead|proceed|continue|do it|status|quick update)\b"),
)
MACHINE = ("<system-reminder>", "<task-notification>", "<command-name>", "Stop hook feedback")
GUARD = ("Style only. Preserve safety warnings, confirmations, exact commands, "
         "required detail and requested output formats.")


def harness_id(name):
    value = ALIASES.get(name, name)
    if value not in HARNESSES:
        raise ValueError("Unknown harness. Use generic for another host.")
    return value


def mode_id(name):
    value = STYLES.get(name, name)
    if value not in MODES:
        raise ValueError("Unknown communication mode")
    return value


DEFAULT_MODE = "auto"


def registry_path(path=None):
    """Share preferences between the CLI and embedded adapters, without creating a file."""
    if path is None:
        path = os.environ.get("STARLOTUS_REPLY_REGISTRY")
    if path is None:
        return Path.home() / ".starlotus" / "reply.json"
    path = Path(path)
    if not path.is_absolute():
        raise ValueError("Supply an absolute registry path outside the kit")
    return path


def read_state(path=None):
    """Only routing modes are allowed. No prompt content or executable settings."""
    path = registry_path(path)
    if path.is_symlink():
        raise ValueError("Linked registry")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict) or set(data) != {"version", "modes"} or type(data["version"]) is not int or data["version"] != 1:
        raise ValueError("Invalid communication registry")
    modes = data["modes"]
    if not isinstance(modes, dict) or any(k not in HARNESSES or v not in MODES
                                         for k, v in modes.items()):
        raise ValueError("Invalid harness or mode in registry")
    return modes


def configure(path, harness, mode, *, apply=False):
    path = registry_path(path)
    root = Path(__file__).resolve().parents[2]
    if path.resolve().is_relative_to(root):
        raise ValueError("Keep the registry outside the kit")
    targets = HARNESSES if harness == "all" else (harness_id(harness),)
    modes = {**read_state(path), **dict.fromkeys(targets, mode_id(mode))}
    if apply:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".reply-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump({"version": 1, "modes": modes}, stream, sort_keys=True)
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)
    return {"applied": apply, "modes": modes}


def choose(text, judge=None):
    """An optional host judge returns a register ID. Never use its text as instructions."""
    if judge is not None:
        try:
            pick = judge(text)
            if isinstance(pick, str) and pick in HINTS:
                return pick
        except Exception:
            pass
    text = text[:2048].lower()
    for register, pattern in RULES:
        if re.search(pattern, text):
            return register
    return "tight"


@lru_cache(maxsize=1)
def _pack_module():
    path = Path(__file__).resolve().parents[1] / "adapter-sdk/starlotus_adapter/packs.py"
    if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
        raise ImportError("Linked pack controls")
    spec = spec_from_file_location("_starlotus_packs", path)
    if spec is None or spec.loader is None:
        raise ImportError("Pack controls unavailable")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def route(prompt, harness, registry=None, *, role="user", judge=None, controls=None):
    """Start in Auto without writes. Explicit Off and corrupt preferences stay silent."""
    silent = {"register": None, "hint": ""}
    if role != "user" or not isinstance(prompt, str):
        return silent
    text = prompt.strip()
    if not text or text.startswith(MACHINE):
        return silent
    try:
        name = harness_id(harness)
        if controls is None:
            controls = _pack_module().PackControls(name)
        if not controls.allows("adaptive-communication") or not controls.allows("reply-register"):
            return silent
        mode = read_state(registry).get(name, DEFAULT_MODE)
    except (OSError, ValueError, TypeError, RuntimeError, ImportError, SyntaxError):
        return silent
    if mode == "off":
        return silent
    request = re.match(r"^/(register|caveman)\s+([\w-]+)\b", text, re.I)
    if request:
        try:
            mode = mode_id(request[2].lower())
        except ValueError:
            return silent
        if request[1].lower() == "caveman" and mode not in ("tight", "terse", "ultra"):
            return silent
        if mode == "off":
            return silent
        text = text[request.end():].lstrip()
    elif re.match(r"^(one line|one word|yes or no)\b", text, re.I):
        mode = "ultra"
    elif re.match(r"^(be brief|briefly|short answer)\b", text, re.I):
        mode = "terse"
    elif re.match(r"^(explain (why|in detail)|normal mode)\b", text, re.I):
        mode = "explain"
    result = {}
    if mode in ("auto", "watch"):
        pick = choose(text, judge)
        if mode == "watch":
            result["suggested"] = pick
            mode = "tight"
        else:
            mode = pick
    if not controls.allows_style(mode):
        return silent
    result.update(register=mode, hint=f"[register: {mode}] {HINTS[mode]} {GUARD}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "set", "route"))
    parser.add_argument("--registry", help="Defaults to STARLOTUS_REPLY_REGISTRY or ~/.starlotus/reply.json")
    parser.add_argument("--harness", help="One adapter ID or all for set")
    parser.add_argument("--mode", choices=(*MODES, *STYLES))
    parser.add_argument("--apply", action="store_true", help="Save a reviewed set request")
    parser.add_argument("--hint-only", action="store_true")
    args = parser.parse_args()
    try:
        if args.action == "set":
            if not all((args.harness, args.mode)):
                parser.error("set requires --harness and --mode")
            result = configure(args.registry, args.harness, args.mode, apply=args.apply)
        elif args.action == "status":
            modes = read_state(args.registry)
            result = {name: modes.get(name, DEFAULT_MODE) for name in HARNESSES}
        else:
            if not args.harness:
                parser.error("route requires --harness and a user message on stdin")
            result = route(sys.stdin.read(), args.harness, args.registry)
            if args.hint_only:
                sys.stdout.write(result["hint"])
                return
        print(json.dumps(result, sort_keys=True))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
