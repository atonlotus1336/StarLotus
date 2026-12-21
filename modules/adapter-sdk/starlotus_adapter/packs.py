"""Local controls for optional host integrations. No plugin discovery or service startup."""
from __future__ import annotations

from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import re
import tempfile

MODES = ("auto", "on", "watch", "off")
ALIASES = {"hermes-os-reference": "hermes", "pi-coding-agent": "pi",
           "claude": "claude-code", "deepseek-harness": "dsh"}
STYLE = {"tight": "caveman", "terse": "caveman", "ultra": "caveman",
         "procedure": "writing-standard", "document": "writing-standard",
         "humanize": "humanizer"}

# Only the built-in guides have message triggers. Other packs need their own host event.
GUIDES = {
    "performance-runtime": (r"performance runtime|(?:warm|persistent|reuse a|reuse the) worker|(?:multiple|several|repeated) drafts|batch verif",
        "For repeated checks on one file with trusted rules, offer modules/performance-runtime/runtime.py. Respect the host and verification modes. Stop on stale input, failure or cancellation. Never apply or automatically retry a draft."),
    "project-extensions": (r"comic pages?|page sequence|missing pages?|ren['’]?py|(?:check|validate|lint) json|duplicate (?:json )?keys?",
        "Use python -IB modules/project-extensions/extensions.py --project ROOT with --pages FOLDER, --renpy FILES or --json FILES only for explicitly selected inputs. Report findings without edits. Never scan other projects."),
    "profile-manager": (r"switch (role|profile)|change (role|profile)|profile manager|revert (role|profile)|reviewer mode",
        "Preview the target role and its tool changes. Require host approval before switching or reverting. Keep each role's notes separate and stop requests from a previous role."),
    "session-continuity": (r"resume|pick up|handoff|hand off|continue (the|this|my)|switch assistant",
        "On pause or resume use the approved task record and recheck the evidence. Keep open decisions and scope. Never copy a private chat or transfer permissions. Stop on missing or changed evidence."),
    "execution-providers": (r"provider|qualif|worker|handoff|dispatch|orca|herdr|prime agent|\bomp\b",
        "Check the selected host and provider before handoff. Require a current role trial and permission. Hold uncertain launches for reconciliation. Never replay a job on a missing reply."),
    "knowledge-graph": (r"knowledge graph|who owns|trace.*(?:link|source)|relationship|dependenc",
        "Use modules/knowledge-graph/graph.py only with approved evidence. Cite the passage, each record and the entity source. State gaps or conflicts. Never use the demo as project evidence."),
    "live-operations": (r"outage|service health|reconnect|service unavailable|connection (?:error|failed|lost)",
        "Check an authorized Live Operations snapshot with monitor.py status. Report stale or missing evidence. Never restart a service or retry a job based on health alone."),
    "execution-efficiency": (r"budget|tokens?|context window",
        "Reserve room for a reply and retain mandatory instructions and evidence. Use modules/execution-efficiency/efficiency.py with measured counts when available. Split tasks that cannot fit."),
    "verified-execution": (r"verif|validat|before writ|check.*draft",
        "Before a supported text edit, use modules/verified-execution/verify.py with an independent trusted policy. Stop on a failed or unavailable check. Never infer permission from a pass."),
    "change-preview": (r"preview|diff|propos.*edit",
        "Before editing, show the source, original and replacement. Use modules/change-preview/preview.py for a single literal replacement. Reject stale inputs and ambiguous matches."),
    "project-review": (r"approv|undo|rollback|review.*change",
        "Offer modules/project-review/review.py inspect for a scoped edit. Leave apply and undo to a human at the terminal. Never simulate approval or bypass a blocked change."),
    "constitution": (r"conflict|override|permission|authority|which rule",
                     "Resolve conflicts by instruction priority. Check claims against evidence."),
    "methodology": (r"implement|build|plan|fix|migrat|deploy",
                    "Define success, verify the result and report unresolved gaps."),
    "master-index": (r"find|locate|where|look up|search",
                     "Use the project's configured index first when locating a resource."),
    "icm": (r"stage|pipeline|workflow|phase",
            "Identify the active stage and load only its required context."),
    "marm": (r"retriev|sources?|research|evidence",
             "Choose exact, semantic or relationship lookup and preserve source references."),
    "retrieval-playbook": (r"research|look up|search|retriev|recall",
                           "Use the narrowest relevant authorized source and verify the match."),
    "reasoning-effort": (r"risk|complex|debug|diagnos|uncertain",
                         "Scale checks to uncertainty, impact and reversibility."),
    "reasoning-shapes": (r"compar|evaluate|alternatives?|trade.?off",
                         "Compare options against the same criteria and test the strongest objection."),
    "guards": (r"delet|overwrit|remove|purge|destructive|reset",
               "Verify the exact target, authorization and recovery path before destructive changes."),
}

# A concise fallback for instruction-only hosts. It never claims to run a tool.
RULES = {
    "execution-inspector": "Use a connected local Inspector for reported timing, retry and token questions. Keep reports private. Never infer usage from missing data.",
    "learning-hooks": "Use the connected Learning Hooks renderer only on eligible final prose. Respect skips. Preserve structured or exact output. Never invent or duplicate a lesson.",
    "memoryweaver": "Recall relevant decisions from the connected store with their sources.",
    "memory-digest": "At session start use a short authorized digest if available.",
    "recipe-miner": "Suggest a draft recipe for repeated successful work. Wait for review.",
    "practice-loop": "Offer a relevant practice task and let the learner decline.",
    "writing-standard": "Use numbered actions for procedures and clear technical prose for manuals.",
    "prime-omp": "Keep proposals separate from host approval and execution.",
    "worker-transport": "Track existing job IDs on reconnect. Avoid duplicate dispatch.",
    "messaging": "Check destination and permission before any outbound message.",
    "n8n": "Treat workflow templates as drafts. Check credentials and triggers before activation.",
    "topology": "Identify the machine responsible for each service before changing it.",
    "maintenance": "Require a verified backup and review before maintenance.",
    "adaptive-communication": "Match tone and detail to the current request and available styles.",
    "reply-register": "Honor explicit turn style preferences and preserve warnings and exact commands.",
    "caveman": "Keep routine replies concise. Preserve instructions and important detail.",
    "humanizer": "When editing prose, preserve facts, attribution, uncertainty and voice.",
    **{key: rule for key, (_, rule) in GUIDES.items()},
}


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,95}", value):
        raise ValueError("Invalid pack or harness ID")
    return value


def settings_path():
    raw = os.getenv("STARLOTUS_PACK_SETTINGS")
    path = Path(raw) if raw is not None else Path.home() / ".starlotus" / "packs.json"
    if not path.is_absolute() or path.is_symlink():
        raise ValueError("Use an absolute, non-linked pack settings file")
    return path


def read_settings():
    path = settings_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict) or set(data) != {"version", "modes"} or data["version"] != 1:
        raise ValueError("Invalid pack settings format")
    modes = data["modes"]
    if not isinstance(modes, dict):
        raise ValueError("Expected pack settings by harness")
    for host, entries in modes.items():
        if identifier(host) in ALIASES or not isinstance(entries, dict):
            raise ValueError("Invalid harness settings")
        for key, mode in entries.items():
            identifier(key)
            if mode not in MODES:
                raise ValueError("Invalid pack mode")
    return modes


def save_settings(modes):
    path = settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".packs-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"version": 1, "modes": modes}, stream, indent=2, sort_keys=True)
            stream.write("\n")
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


@lru_cache(maxsize=1)
def _lesson_renderer(source):
    spec = spec_from_file_location("_starlotus_learning_hooks", source)
    if spec is None or spec.loader is None:
        raise ImportError("Learning Hooks unavailable")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.extend


class PackControls:
    """One consistent snapshot per event. Re-read for the next event."""

    def __init__(self, harness):
        self.host = ALIASES.get(identifier(harness), harness)
        self.settings = read_settings()
        self.watching = []

    def effective(self, key):
        identifier(key)
        for scope in (self.host, "all"):
            if key in self.settings.get(scope, {}):
                return self.settings[scope][key], scope
        return "auto", "default"

    def allows(self, key, *, relevant=True):
        mode, _ = self.effective(key)
        if mode == "watch" and relevant and key not in self.watching:
            self.watching.append(key)
        return mode == "on" or (mode == "auto" and relevant)

    def run(self, key, callback, *, relevant=True):
        """Call only a host-supplied optional action, never a safety or authorization gate."""
        if self.allows(key, relevant=relevant):
            return callback()
        return None

    def final_reply(self, selected, reply, *, kind=None, final=False, turn=None,
                    suppress=False, project_mode="auto", config=None):
        """Optional display step. Keep protocol and tool responses outside this path."""
        key = "learning-hooks"
        if (not isinstance(selected, (tuple, list, set, frozenset, dict)) or key not in selected
                or project_mode not in MODES or project_mode == "off"
                or kind != "prose" or final is not True or suppress is not False
                or type(turn) is not int or turn < 1 or type(reply) not in (str, bytes)):
            return reply
        mode = self.effective(key)[0]
        if mode == "off":
            return reply
        if "watch" in (mode, project_mode):
            if key not in self.watching:
                self.watching.append(key)
            return reply
        # Only import the installed sibling module. Never use a project path.
        source = Path(__file__).resolve().parents[2] / key / "lessons.py"
        try:
            if source.parent.is_symlink() or source.is_symlink() or not source.is_file():
                return reply
            return _lesson_renderer(source)(reply, kind=kind, final=final, turn=turn,
                                            suppress=suppress, mode=mode, config=config)
        except (ImportError, OSError, SyntaxError, ValueError, AttributeError):
            return reply

    def allows_style(self, register):
        return register not in STYLE or self.allows(STYLE[register])

    def guidance(self, selected, prompt):
        text = prompt[:2048].lower()
        return tuple(rule for key, (pattern, rule) in GUIDES.items()
                     if key in selected
                     and (key != "performance-runtime" or self.effective("verified-execution")[0] not in ("off", "watch"))
                     and (key != "knowledge-graph" or self.effective("marm")[0] not in ("off", "watch"))
                     and self.allows(key, relevant=bool(re.search(pattern, text))))
