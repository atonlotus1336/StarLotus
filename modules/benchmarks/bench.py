"""Paired local trials using one preinstalled model. No automatic download or remote endpoint."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import re
from statistics import median
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT), str(ROOT / "modules/marm"), str(ROOT / "modules/orchestration-core")]
from tasks import NOTES, TASKS, score
from index import build
from starlotus_core.stdio import ProjectTools

ARMS = ("full", "keyword", "starlotus")
MODEL = "qwen3:1.7b"
OPTIONS = {"num_ctx": 2048, "num_predict": 96, "temperature": 0.2}
SYSTEM = ("Repair a Python return expression using the supplied project notes. "
          "Return JSON with a single string field named expression. Use only the named parameters, "
          "integer or Boolean literals, parentheses, comparisons, +, -, and, or, not. "
          "Do not include return, function calls, code fences or explanations.")
FORMAT = {"type": "object", "properties": {"expression": {"type": "string"}},
          "required": ["expression"], "additionalProperties": False}


def request(endpoint, body=None):
    connection = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        connection.request("GET" if body is None else "POST", "/api/" + endpoint,
                           None if body is None else json.dumps(body), {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"local model endpoint returned {response.status}")
        return json.loads(response.read(1_000_000))
    finally:
        connection.close()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def setup(folder):
    source, db = folder / "notes.jsonl", folder / "example.db"
    source.write_text("".join(json.dumps(dict(project="Sample", kind="document", source=key, id=key,
                                               state="active", text=text)) + "\n"
                              for key, text in NOTES.items()), encoding="utf8", newline="\n")
    build(db, "Sample", [source])
    service = ProjectTools(db, "Sample")
    service.discover()
    return service


def select(arm, question, service):
    if arm == "full":
        return list(NOTES)
    if arm == "keyword":
        def terms(s):
            return set(re.findall(r"\w+", s.lower()))
        query = terms(question)
        return sorted(NOTES, key=lambda key: -len(query & terms(key + " " + NOTES[key])))[:2]
    if arm != "starlotus":
        raise ValueError("unknown condition")
    hits = service.call("star_search", {"query": question})[:2]
    if any(h["excerpt"] != NOTES[h["id"]] for h in hits):
        raise ValueError("retrieval returned unexpected content")
    return [h["id"] for h in hits]


def messages(task, ids, mode="repair"):
    _, question, names, wrong, _, cases = task
    types = ", ".join(f"{name}: {type(value).__name__}" for name, value in zip(names.split(), cases[0]))
    notes = "\n".join(f"- {NOTES[key]}" for key in ids)
    text = (f"{question}\nParameters: {types}. Integers are nonnegative.\n"
            f"Broken expression: {wrong}\nProject notes:\n{notes}\nReturn the corrected expression.")
    system = SYSTEM
    if mode == "implement":
        system = system.replace("Repair a", "Write a")
        text = text.replace(f"Broken expression: {wrong}\n", "").replace("corrected expression", "expression")
    elif mode != "repair":
        raise ValueError("unknown mode")
    return [dict(role="system", content=system), dict(role="user", content=text)]


def schedule():
    for trial in range(3):
        for i, task in enumerate(TASKS):
            offset = (i + trial) % 3
            for arm in ARMS[offset:] + ARMS[:offset]:
                yield task, trial, arm


def run_one(service, task, trial, arm, mode):
    start = time.perf_counter_ns()
    ids = select(arm, task[1], service)
    prompt = messages(task, ids, mode)
    before = time.perf_counter_ns()
    data = request("chat", dict(model=MODEL, messages=prompt, think=False, stream=False, format=FORMAT,
                                options=dict(OPTIONS, seed=100 + trial)))
    end = time.perf_counter_ns()
    if not data.get("done") or data.get("model") != MODEL or data.get("done_reason") not in ("stop", "length"):
        raise ValueError("incomplete local model response")
    text = data["message"]["content"]
    try:
        obj = json.loads(text)
        answer = obj["expression"] if set(obj) == {"expression"} and isinstance(obj["expression"], str) else ""
    except (KeyError, ValueError, TypeError):
        answer = ""
    if data["done_reason"] == "length":
        answer = ""
    return dict(task=task[0], trial=trial, arm=arm, notes=ids, expression=answer,
                prompt_sha256=digest(json.dumps(prompt, sort_keys=True).encode()),
                outcome=score(task, answer), input_tokens=data["prompt_eval_count"],
                output_tokens=data["eval_count"], cached_tokens=data.get("prompt_eval_cached_count"),
                preparation_ns=before-start, wall_ns=end-start, server_ns=data["total_duration"],
                prompt_ns=data["prompt_eval_duration"], generation_ns=data["eval_duration"],
                load_ns=data["load_duration"], stop=data["done_reason"])


def installed_model():
    models = [m for m in request("tags")["models"] if m["name"] == MODEL and m["details"]["format"] == "gguf"]
    if len(models) != 1 or models[0].get("remote_host"):
        raise RuntimeError("expected one installed local GGUF model")
    return models[0]["digest"]


def run(output, mode):
    if output.exists():
        raise FileExistsError(output)
    model_digest = installed_model()
    with tempfile.TemporaryDirectory() as path:
        start = time.perf_counter_ns()
        service = setup(Path(path))
        setup_ns = time.perf_counter_ns()-start
        warm = request("chat", dict(model=MODEL, messages=[{"role":"user", "content":"Reply OK."}],
                                    think=False, stream=False, options=dict(OPTIONS, num_predict=5)))
        receipt = dict(schema=1, mode=mode, model=MODEL, digest=model_digest, options=OPTIONS,
                       runtime=request("version")["version"], platform=sys.platform,
                       python=sys.version.split()[0], setup_ns=setup_ns, warmup_ns=warm["total_duration"],
                       tasks_sha256=digest((HERE / "tasks.py").read_bytes()), rows=[])
        log = output.with_suffix(".trials.jsonl")
        with log.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(receipt) + "\n")
            for task, trial, arm in schedule():
                row = run_one(service, task, trial, arm, mode)
                receipt["rows"].append(row)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                print(len(receipt["rows"]), task[0], arm, row["outcome"], row["input_tokens"], flush=True)
        with output.open("x", encoding="utf8", newline="\n") as handle:
            json.dump(receipt, handle, indent=2)
            handle.write("\n")


def summarize(receipt, service):
    """Reproduce prompts, note selection and scoring. Times are observations, not attestations."""
    mode = receipt["mode"]
    if (receipt["schema"] != 1 or receipt["model"] != MODEL or receipt["options"] != OPTIONS
            or not re.fullmatch("[a-f0-9]{64}", receipt["digest"])
            or receipt["tasks_sha256"] != digest((HERE / "tasks.py").read_bytes())):
        raise ValueError("incompatible experiment")
    rows = receipt["rows"]
    timings = ("wall_ns", "server_ns", "prompt_ns", "generation_ns", "preparation_ns", "load_ns")
    for key in ("setup_ns", "warmup_ns"):
        if type(receipt[key]) is not int or receipt[key] < 0:
            raise ValueError("missing setup measurement")
    for (task, trial, arm), row in zip(schedule(), rows, strict=True):
        if (task[0], trial, arm) != (row["task"], row["trial"], row["arm"]):
            raise ValueError("missing, duplicated or reordered trial")
        ids = select(arm, task[1], service)
        prompt = messages(task, ids, mode)
        if (ids != row["notes"] or digest(json.dumps(prompt, sort_keys=True).encode()) != row["prompt_sha256"]
                or row["outcome"] != score(task, row["expression"])
                or row["stop"] not in ("stop", "length")
                or (row["stop"] == "length" and row["expression"])):
            raise ValueError("note, prompt or result mismatch")
        if (any(type(row[k]) is not int or row[k] < 0 for k in (*timings, "input_tokens", "output_tokens"))
                or row["input_tokens"] == 0 or row["output_tokens"] > OPTIONS["num_predict"]
                or row["input_tokens"] + row["output_tokens"] > OPTIONS["num_ctx"]
                or row["preparation_ns"] > row["wall_ns"] or row["wall_ns"] == 0
                or (row["cached_tokens"] is not None and (type(row["cached_tokens"]) is not int
                    or not 0 <= row["cached_tokens"] <= row["input_tokens"]))):
            raise ValueError("invalid measurement")
    results = {}
    wins = {}
    for arm in ARMS:
        group = [r for r in rows if r["arm"] == arm]
        wins[arm] = [r["outcome"] == "pass" for r in group]
        totals = {k: sum(r[k] for r in group) for k in (*timings, "input_tokens", "output_tokens")}
        setup = receipt["setup_ns"] if arm == "starlotus" else 0
        results[arm] = dict(passed=sum(wins[arm]), total=len(group),
                            invalid=sum(r["outcome"] == "invalid" for r in group),
                            relevant=sum(r["task"] in r["notes"] for r in group),
                            median_ms=round(median(r["wall_ns"] for r in group) / 1e6, 2),
                            seconds_with_setup=round((totals["wall_ns"] + setup) / 1e9, 3),
                            **totals)
    for arm in ARMS[:-1]:
        paired = [i-j for i, j in zip(wins["starlotus"], wins[arm])]
        results[arm]["starlotus_wins_ties_losses"] = [paired.count(i) for i in (1, 0, -1)]
    return results


def replay(path):
    data = json.loads(path.read_bytes())
    with tempfile.TemporaryDirectory() as raw:
        service = setup(Path(raw))
        if "rows" in data:
            return {data["mode"]: summarize(data, service)}
        if (set(data) != {"repair", "implement"} or any(k != v["mode"] for k, v in data.items())
                or len({v["digest"] for v in data.values()}) != 1):
            raise ValueError("missing or inconsistent comparison")
        return {k: summarize(v, service) for k, v in data.items()}


QUESTIONS = [
    ("Why did the Fern project choose its export format?", "D-17"),
    ("How do I get the length of a Python list?", None),
    ("What belongs in the first row of Fern's import file?", "D1"),
    ("What is the result of 7 // 2 in Python?", None),
    ("Which team owns the Import service in Fern?", "G2"),
    ("Which Python keyword defines a function?", None),
]
SEARCH = dict(type="function", function=dict(
    name="star_search", description="Search the Fern project's decisions, documentation and service inventory.",
    parameters=dict(type="object", required=["query"], properties={"query": {"type": "string"}})))


def choice(output):
    """Probe just the model's first action. Never execute any other tool or model output."""
    if output.exists():
        raise FileExistsError(output)
    data = dict(model=MODEL, digest=installed_model(), runtime=request("version")["version"], rows=[])
    with tempfile.TemporaryDirectory() as raw:
        db = Path(raw) / "fern.db"
        build(db, "Fern", [ROOT / "modules/marm/example.json"])
        service = ProjectTools(db, "Fern")
        for prompt, expected in QUESTIONS:
            reply = request("chat", dict(model=MODEL, stream=False, think=False, tools=[SEARCH],
                            options=dict(OPTIONS, seed=100), messages=[dict(role="user", content=prompt)]))
            calls = reply["message"].get("tool_calls") or []
            query, hits = None, []
            if len(calls) == 1:
                fn = calls[0].get("function", {})
                args = fn.get("arguments")
                if (fn.get("name") == "star_search" and isinstance(args, dict) and set(args) == {"query"}
                        and isinstance(args["query"], str) and len(args["query"]) <= 1024
                        and 1 <= len(re.findall(r"\w+", args["query"])) <= 32):
                    query = args["query"]
                    hits = [hit["id"] for hit in service.call("star_search", args)]
            data["rows"].append(dict(prompt=prompt, expected=expected, calls=len(calls), query=query,
                                     hits=hits, stop=reply["done_reason"]))
    with output.open("x", encoding="utf8", newline="\n") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--run-local", type=Path, help="Call only the local model and save a new file")
    actions.add_argument("--tool-choice", type=Path, help="Ask the local model six questions with search available")
    actions.add_argument("--verify", type=Path, nargs="?", const=HERE / "results.json",
                         help="Replay scoring offline, defaulting to the bundled experiments")
    parser.add_argument("--mode", choices=("repair", "implement"), default="repair")
    args = parser.parse_args()
    if args.tool_choice:
        choice(args.tool_choice)
    elif args.run_local:
        run(args.run_local, args.mode)
    else:
        print(json.dumps(replay(args.verify or HERE / "results.json"), indent=2))
