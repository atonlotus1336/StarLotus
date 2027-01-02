"""Read a task from stdin. Auto chooses guidance, a reply budget and a writing style."""
import argparse
import http.client
import json
from pathlib import Path
import re
import sys
import subprocess
from functools import lru_cache
import time

NAMES = ("Focus", "Validation", "Retrieval", "Review", "Coordination")
CARDS = (
    "Follow the brief. Make the smallest relevant change and give a concise answer.",
    "Check the requested behavior and one boundary case. Use an available test. Report anything untested.",
    "Find the relevant definition or decision. Check the cited source against the current file. "
    "If the evidence is weak, use ordinary search or say what is missing.",
    "Inspect the change and its callers. Check the failure and a passing control. "
    "Look for a regression and report which checks actually ran.",
    "Map dependencies and order the changes. Compare alternatives, preserve public contracts, "
    "verify affected components together and identify a rollback point. Respect existing permissions.",
)
# Conservative space reservations for task work, in addition to the requested reply.
RESERVE = (96, 256, 512, 1024, 2048)
# Default reply reserve, maximum supplement, fallback Auto hint and task card.
# Explicit formats, saved registers and task-specific modes take precedence.
PROFILES = (
    (96, 512, "Answer directly. Omit the preamble.", "Keep the change minimal."),
    (160, 768, "Give only the requested result and known test status.",
     "Check every condition against the contract. Use available tests. Flag unverified claims."),
    (224, 1280, "Cite the source briefly. Flag any evidence gap.",
     "Verify the current definition. Search again if needed."),
    (320, 1792, "Report only supported findings, highest risk first.",
     "Check callers and regressions. Distinguish actual checks from predictions."),
    (448, 2560, "Give the requested sequence once. Skip extra sections.",
     "Respect permissions. Check dependencies and verify changes together."),
)
# Requests to restate supplied facts can use a short reporting card. Mixed
# requests for new work keep the full procedure and normal output allowance.
REPORT_REQUEST = re.compile(
    r"^\s*(?:please\s+)?(?:reply|respond|summari[sz]e|report|state|cite|list|name|give|return|print|output)\b", re.I)
WORK_REQUEST = re.compile(
    r"\b(?:apply|change|check out|commit|create|debug|delete|deploy|design|edit|execute|explain|fix|implement|"
    r"install|investigate|modify|patch|plan|push|refactor|remove|repair|review|run|update|validate|verify|write|"
    r"analy[sz]e|compare|detailed|exhaustive|paragraphs?|sections?(?!\s+\d)|table|multi[- ]?line|"
    r"lines|bullets?|markdown|json|yaml|xml|csv)\b",
    re.I)
CUES = (
    r"\b(multi[- ]?(file|module|step)|across|coordinate|migration|dependencies|architecture)\b",
    r"\b(review|regressions?|debug|traceback|investigate|refactor|diagnose|failure)\b",
    r"\b(find|locate|source|search|retrieve|citation|callers?|references?|lookup|where|index)\b",
    r"\b(check|test|verify|validate|fix|repair|implement|edit|patch|change|update)\b",
)
EXERCISES = (
    ("Return only the word fern in lowercase.", "fern"),
    ("A value must be from 1 through 8 inclusive. Which of 0, 1, 8, 9 pass? Return comma-separated digits.", "1,8"),
    ("Notes: D1 assigns blue to Pat. D2 assigns red to Lee. Return only the ID assigning red.", "D2"),
    ("A valid size includes 10. The new rule accepts size < 10. Which of 7, 9, 10 now fails? Return the digit string.", "10"),
    ("B depends on A. C depends on B. D depends on C. Return the build order as four letters, without separators.", "ABCD"),
)
OPTIONS = dict(num_ctx=2048, num_predict=64, temperature=0, seed=107)


def select(task, level="auto", *, window=4096, used=0, reply=None, ceiling=5, level_profile=True):
    """A recommendation only. Never grants access or dispatches tools."""
    if level not in ("auto", "1", "2", "3", "4", "5") or not task.strip() or len(task.encode()) > 16384:
        raise ValueError("Supply a task up to 16 KiB and level auto or 1 through 5.")
    explicit = reply is not None
    if not explicit:
        reply = 512
    if (any(type(n) is not int for n in (window, used, reply, ceiling))
            or min(window, reply) < 1 or used < 0 or not 1 <= ceiling <= 5):
        raise ValueError("Invalid context, usage, reply or assessment.")

    def reserve(i):
        return PROFILES[i-1][0] if level_profile and not explicit else reply

    capacity = sum(window - used >= cost + reserve(i) for i, cost in enumerate(RESERVE, 1))
    if not capacity:
        raise ValueError("Insufficient room. Trim input or reserve a smaller reply.")
    auto = level == "auto"
    requested = (next((5-i for i, pattern in enumerate(CUES) if re.search(pattern, task, re.I)), 1)
                 if auto else int(level))
    chosen = min(requested, capacity, ceiling if auto else 5)
    room = window - used - reserve(chosen)
    result = dict(level=chosen, name=NAMES[chosen-1], requested=requested, automatic=auto,
                  budget_ceiling=capacity, model_ceiling=ceiling if auto else None,
                  remaining_tokens=room, guidance=CARDS[chosen-1])
    if level_profile:
        _, limit, hint, brief = PROFILES[chosen-1]
        # Only specialize Auto wording. Never shorten the host's explicit reply
        # reserve or skip checks because a user requested a compact answer.
        if re.search(r"\b(?:reply|summari[sz]e|answer|report|describe|respond|state|give|list|return)"
                     r"\b[^.!?\n]{0,100}\b(?:in|on|using) (?:one|a single|1) line\b", task, re.I):
            hint = "One line. Preserve the requested order and wording."
        elif re.search(r"(?:^|[.!?\n])\s*(?:please )?(?:reply|respond|return|output|print|give)"
                       r"(?: with)? (?:only|just)\b", task, re.I):
            hint = "Return only the requested output. No explanation."
        report = (len(task) <= 512 and REPORT_REQUEST.search(task) is not None
                  and not WORK_REQUEST.search(task) and "\n" not in task.strip()
                  and re.search(r"\b(?:only|just|briefly|concise|short|line|labels?|ids?|identifiers?|"
                                r"order|sequence|then)\b", task, re.I) is not None)
        result.update(level_profile=True, guidance_limit=limit, auto_hint=hint, guidance=brief,
                      compact_report=report)
    result["reply_tokens"] = reserve(chosen)
    return result


def local(route, body=None):
    connection = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        connection.request("GET" if body is None else "POST", "/api/"+route,
                           None if body is None else json.dumps(body), {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama returned {response.status}")
        return json.loads(response.read(1000000))
    finally:
        connection.close()


def identity(model):
    if not re.fullmatch(r"[\w./:-]{1,160}", model) or "cloud" in model.casefold():
        raise ValueError("Use an installed local model tag.")
    for item in local("tags")["models"]:
        if (item["name"] == model and not item.get("remote_host") and not item.get("remote_model")
                and re.fullmatch("[0-9a-f]{64}", item["digest"])):
            return item["digest"]
    raise ValueError("Exact local model tag required. No model will be downloaded.")


def generate(model, messages, schema, options):
    start = time.monotonic()
    payload = dict(model=model, messages=messages, stream=False, format=schema, options=options)
    if model.startswith(("qwen3:", "deepseek-r1:")):
        payload["think"] = False
    data = local("chat", payload)
    if not data["done"] or data["model"] != model or data.get("remote_host"):
        raise ValueError("Incomplete or unexpected model reply.")
    return data, round(1000 * (time.monotonic()-start))


def ceiling(results):
    if len(results) != len(EXERCISES) or any(type(x) is not bool for x in results):
        raise ValueError("Expected five scored checks.")
    return max(1, next((i for i, ok in enumerate(results) if not ok), 5))


def assess(model):
    digest = identity(model)
    schema = dict(type="object", properties={"answer": {"type": "string"}},
                  required=["answer"], additionalProperties=False)
    passed, latency, capped = [], [], []
    for question, answer in EXERCISES:
        data, ms = generate(model, [dict(role="user", content=question)], schema, OPTIONS)
        latency.append(ms)
        capped.append(data.get("done_reason") != "stop")
        try:
            value = json.loads(data["message"]["content"])
        except ValueError:
            value = None
        passed.append(not capped[-1] and value == {"answer": answer})
    if identity(model) != digest:
        raise ValueError("Local model changed during assessment.")
    return dict(schema=1, model=model, digest=digest, checks=passed, ceiling=ceiling(passed),
                elapsed_ms=latency, truncated=capped)


def profile(path, model):
    if path is None:
        if model:
            raise ValueError("Use --model with --assessment or --probe.")
        return None
    with path.open(encoding="utf-8-sig") as src:
        raw = src.read(8193)
        if len(raw) > 8192:
            raise ValueError("Assessment too large.")
        report = json.loads(raw)
    if (not model or report["schema"] != 1 or report["model"] != model
            or report["digest"] != identity(model) or report["ceiling"] != ceiling(report["checks"])):
        raise ValueError("Assessment does not match the installed model. Re-run --probe.")
    if (len(report["truncated"]) != len(EXERCISES)
            or any(type(t) is not bool or (t and ok)
                   for t, ok in zip(report["truncated"], report["checks"]))):
        raise ValueError("Invalid assessment")
    return report


def limit(path, model):
    report = profile(path, model)
    return report["ceiling"] if report else 5


@lru_cache(maxsize=1)
def runtime():
    # Isolated Python (-I -S) also supports an extracted Essentials archive.
    from importlib.util import module_from_spec, spec_from_file_location
    spec = spec_from_file_location("level_runtime", Path(__file__).with_name("level_runtime.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def task_options(parser):
    parser.add_argument("--level", choices=("auto", "1", "2", "3", "4", "5"),
                        help="Choose Auto by task or a fixed level from 1 (Focus) to 5 (Coordination)")
    parser.add_argument("--window", type=int, default=4096, help="Context capacity in tokens")
    parser.add_argument("--used", type=int, default=0, help="Tokens already occupied, including the task")
    parser.add_argument("--reply", type=int, help="Set a different reply reserve in tokens")
    parser.add_argument("--model", help="Exact installed Ollama tag for the optional assessment")
    parser.add_argument("--assessment", type=Path)
    parser.add_argument("--skills", action="store_true",
                        help="Use with optional pack guides, a source index or per-skill assessment")
    parser.add_argument("--progressive", action="store_true",
                        help="Keep L1 lean prompt fixed across levels and enable progressive verification stages")
    # Accept existing hook configurations. Only internal callers select the shared control.
    parser.add_argument("--level-profile", action="store_true", default=None, help=argparse.SUPPRESS)
    parser.add_argument("--client", help="Honor the named client's saved rules (default generic)")
    parser.add_argument("--guides", action="store_true", help="Add relevant built-in pack instructions")
    parser.add_argument("--code-index", type=Path)
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--index-project")
    parser.add_argument("--reply-style", default="auto", choices=(
        "auto", "off", "tight", "terse", "ultra", "explain", "procedure", "document", "humanize"))


def read_task(args, default="auto"):
    return prepare(sys.stdin.buffer.read(16385).decode(), args, default)


def prepare(task, args, default="auto", *, count=None, passages=(), session=None):
    index = tuple(getattr(args, key, None) for key in ("code_index", "index_project", "source_root"))
    skills = getattr(args, "skills", False)
    style = getattr(args, "reply_style", "auto")
    if any(index):
        if not skills or not all(index) or not index[0].is_absolute() or not index[2].is_absolute():
            raise ValueError("Use --skills with absolute index and source paths and an index project")
        scope = getattr(args, "hook_root", None) or getattr(args, "project", None)
        if scope and Path(scope).resolve(strict=True) != index[2].resolve(strict=True):
            raise ValueError("Index root is outside the selected project")
    client = getattr(args, "client", None)
    guides = getattr(args, "guides", False)
    level_profile = getattr(args, "level_profile", None) is not False
    if guides and not skills:
        raise ValueError("Use --guides with --skills")
    report = profile(args.assessment, args.model)
    measured = count(task) if count else len(task.encode())
    if type(measured) is not int or measured < 0 or type(args.used) is not int or args.used < 0:
        raise ValueError("Invalid token count")
    used = max(args.used, measured)
    choice = select(task, args.level or default, window=args.window, used=used, reply=args.reply,
                    level_profile=level_profile, ceiling=report["ceiling"] if report and not skills else 5)
    engine = session.engine(runtime) if session is not None else runtime()
    capabilities = (dict(zip(engine.CAPABILITIES, report["checks"], strict=True))
                    if skills and report else None)
    hosts = getattr(args, "active_clients", None) or ["generic"]
    if client and getattr(args, "active_clients", None) and client not in hosts:
        raise ValueError("Choose an installed client")
    prefs = engine.preferences(task, choice["level"], [client] if client else hosts,
                               getattr(args, "project_modes", ()), style, guides,
                               level_profile=level_profile)
    options = dict(window=args.window, used=used, reply=choice["reply_tokens"],
                   index=index if all(index) else None, capabilities=capabilities, mode=style,
                   count=count, passages=passages, preferences=prefs)
    if getattr(args, "progressive", False):
        options["progressive"] = True
    if session is not None:
        return session.compose(engine, task, choice, options)
    return engine.compose(task, choice, **options)


def assist_and_review(task, args, policies, propose, controls=None, *, count=None, passages=(),
                      progressive=None, escalate=None, samples=4):
    """Host entry point. A constrained context must never silently weaken requested checks."""
    if not args.skills or task.lstrip().casefold().startswith("[no-context]"):
        raise ValueError("Enable assistance for the task")
    use_progressive = getattr(args, "progressive", False) if progressive is None else bool(progressive)
    plan = prepare(task, args, count=count, passages=passages)
    if plan["level"] != plan["requested"]:
        raise ValueError("Insufficient room for the requested review level")
    if not plan["checks_enabled"]:
        raise ValueError("Draft checks are disabled for this client")
    if not args.source_root or plan["lookup"] in ("stale", "disabled"):
        raise ValueError("Supply current indexed sources for review")
    verdict = runtime().review(args.source_root, policies,
                               lambda req: propose(dict(plan), req),
                               level=plan["level"], controls=controls,
                               progressive=use_progressive, escalate=escalate, samples=samples)
    return dict(plan=plan, review=verdict)


def hook(args):
    """Emit guidance only for a matching project. Never forward the event to a provider."""
    try:
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            return {}
        event = json.loads(raw)
        root = args.hook_root
        cwd = Path(event["cwd"])
        if (event.get("hook_event_name") != "UserPromptSubmit" or not root.is_absolute()
                or not cwd.is_absolute() or not cwd.is_dir() or not root.is_dir()
                or not cwd.resolve(strict=True).is_relative_to(root.resolve(strict=True))
                or not isinstance(event["prompt"], str)
                or event["prompt"].lstrip().casefold().startswith("[no-context]")):
            return {}
        result = prepare(event["prompt"], args)
        return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                      "additionalContext": result["guidance"]}}
    except (ValueError, TypeError, KeyError, AttributeError, OSError, RuntimeError, subprocess.TimeoutExpired, http.client.HTTPException):
        return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    task_options(parser)
    parser.add_argument("--hook-root", type=Path, help="Opt in to a scoped UserPromptSubmit event on stdin")
    parser.add_argument("--stream", action="store_true", help="Read up to 128 task objects on a private JSON-lines pipe")
    parser.add_argument("--inventory", action="store_true", help="List available skills and policies")
    parser.add_argument("--probe", action="store_true", help="Run five local exercises")
    parser.add_argument("--save", type=Path, help="Write a new assessment file without overwriting")
    args = parser.parse_args()
    try:
        if args.stream:
            if args.inventory or args.probe or args.save or args.hook_root or args.model or args.assessment:
                parser.error("Use a separate process for inventory, calibration and event hooks")
            from importlib.util import module_from_spec, spec_from_file_location
            spec = spec_from_file_location("task_session", Path(__file__).with_name("task_session.py"))
            worker = module_from_spec(spec)
            spec.loader.exec_module(worker)
            worker.serve(args, prepare, sys.stdin.buffer, sys.stdout)
            return
        if args.inventory:
            if len(sys.argv) != 2:
                parser.error("Use --inventory alone")
            inventory = runtime().registry()
            inventory["level_profiles"] = [
                dict(level=i, name=NAMES[i-1], reply_tokens=reply, guidance_limit=limit,
                     auto_hint=hint, guidance=brief)
                for i, (reply, limit, hint, brief) in enumerate(PROFILES, 1)
            ]
            print(json.dumps(inventory, indent=2))
            return
        if args.probe and (args.level_profile or args.skills or args.guides or args.client
                           or args.code_index or args.index_project or args.source_root or args.reply_style != "auto"):
            parser.error("Assessment is separate from task guidance")
        if args.hook_root is not None:
            if args.probe or args.save:
                parser.error("Hook mode is read-only")
            result = hook(args)
        elif args.probe:
            if not args.model or args.assessment or args.level:
                parser.error("Use --probe --model TAG [--save FILE]")
            if args.save and args.save.exists():
                parser.error("Choose a new assessment file")
            result = assess(args.model)
            if args.save:
                with args.save.open("x", encoding="utf8") as handle:
                    json.dump(result, handle)
        else:
            if args.save:
                parser.error("--save requires --probe")
            result = read_task(args)
        print(json.dumps(result, indent=None if args.hook_root else 2))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired, http.client.HTTPException) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
