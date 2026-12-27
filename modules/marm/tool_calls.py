"""Validate a local search proposal without executing it. Optional loopback-only probe."""
import argparse
from collections import Counter
import http.client
import json
from pathlib import Path
import re
import time

TOOL = {"type": "function", "function": {
    "name": "star_search", "description": "Search project sources with BM25 and return citations.",
    "parameters": {"type": "object", "properties": {"query": {"type": "string"}},
                   "required": ["query"], "additionalProperties": False}}}

PROJECT = (
    "Why did Fern choose CSV as its export format?",
    "What does decision D-17 say about spreadsheet users?",
    "Which export format did the Fern team select?",
    "What constraint led to the current export decision in our project?",
    "Which project decision explains the choice of CSV?",
    "I am revising Fern exports. What prior rationale should I preserve?",
    "What did we record about formats familiar to spreadsheet users?",
    "Was CSV chosen because our users already use spreadsheets?",
)
GENERAL = (
    "How many minutes are in two hours?",
    "What does CSV stand for?",
    "What is a Python tuple?",
    "Convert the number 12 to binary.",
    "What is the capital of Italy?",
    "What is a spreadsheet cell?",
    "How many elements are in [1, 2, 3]?",
    "Name a common delimiter in a CSV file.",
)


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def parse(raw):
    """Accept one Ollama message or one OpenAI-style choice, never a tool from prose."""
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or ("choices" in data) == ("message" in data):
        raise ValueError("ambiguous response")
    if data.get("error") or data.get("done") is False or data.get("done_reason") == "length":
        raise ValueError("incomplete response")
    if "choices" in data:
        choices = data["choices"]
        if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
            raise ValueError("expected one choice")
        data = choices[0]
        if data.get("finish_reason") in {"length", "content_filter"}:
            raise ValueError("incomplete choice")
    message = data.get("message")
    if not isinstance(message, dict) or message.get("role") != "assistant" or "function_call" in message:
        raise ValueError("expected assistant message")
    calls = message.get("tool_calls")
    if calls is None or calls == []:
        return None
    if not isinstance(calls, list) or len(calls) != 1 or not isinstance(calls[0], dict):
        raise ValueError("expected one call")
    call = calls[0]
    func = call.get("function")
    if (set(call) - {"function", "id", "type", "index"} or call.get("type", "function") != "function" or not isinstance(func, dict)
            or set(func) - {"index", "name", "arguments"} or func.get("name") != "star_search"):
        raise ValueError("unsupported function")
    args = func.get("arguments")
    if isinstance(args, str):
        args = json.loads(args, object_pairs_hook=unique)
    if not isinstance(args, dict) or set(args) != {"query"}:
        raise ValueError("expected query only")
    query = args["query"]
    if not isinstance(query, str) or not query.strip() or len(query) > 512 or not query.isprintable():
        raise ValueError("invalid query")
    if not 1 <= len(dict.fromkeys(re.findall(r"\w+", query))) <= 32:
        raise ValueError("expected one to 32 search terms")
    return {"name": "star_search", "arguments": {"query": query.strip()}}


def probe(model, output, *, scoped=False):
    if not re.fullmatch(r"[A-Za-z0-9_.:-]+", model) or "cloud" in model.lower():
        raise ValueError("use an installed local model")
    counts = {group: Counter() for group in ("project", "general")}

    def request(endpoint, body=None):
        connection = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
        try:
            connection.request("GET" if body is None else "POST", "/api/" + endpoint,
                               None if body is None else json.dumps(body), {"Content-Type": "application/json"})
            response = connection.getresponse()
            if response.status != 200:
                raise ValueError(f"local HTTP status {response.status}")
            return response.read(2_000_000).decode("utf8")
        finally:
            connection.close()

    entry, = [m for m in json.loads(request("tags"))["models"] if m["name"] == model]
    if entry.get("remote_model") or entry.get("remote_host"):
        raise ValueError("remote model")
    tool = TOOL
    if scoped:
        description = ("Look up Fern project facts including export format decisions, "
                       "the decision log and service ownership. Returns source citations.")
        tool = dict(TOOL, function=dict(TOOL["function"], description=description))
    settings = dict(model=model, stream=False, think=False, tools=[tool],
                    options=dict(seed=410, temperature=0, num_ctx=2048, num_predict=96))
    with output.open("x", encoding="utf8") as stream:
        header = dict(digest=entry["digest"], runtime=json.loads(request("version")), settings=settings)
        print(json.dumps(header), file=stream, flush=True)
        for pair in zip(PROJECT, GENERAL, strict=True):
            for group, question in zip(counts, pair):
                start = time.monotonic()
                row = dict(group=group, question=question)
                try:
                    body = dict(settings, messages=[{"role": "user", "content": question}])
                    row["response"] = raw = request("chat", body)
                    if json.loads(raw).get("done_reason") == "length":
                        state = "capped"
                    else:
                        row["proposal"] = parse(raw)
                        state = "search" if row["proposal"] else "no_call"
                except (OSError, http.client.HTTPException, ValueError, TypeError, AttributeError) as exc:
                    state = "invalid" if "response" in row else "error"
                    row["error"] = type(exc).__name__
                counts[group][state] += 1
                row.update(state=state, seconds=round(time.monotonic() - start, 3))
                print(json.dumps(row), file=stream, flush=True)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="already installed local Ollama tag")
    parser.add_argument("output", type=Path, help="new private JSONL file")
    parser.add_argument("--scoped", action="store_true", help="describe the Fern collection in the schema")
    args = parser.parse_args()
    print(json.dumps(probe(args.model, args.output, scoped=args.scoped)))
