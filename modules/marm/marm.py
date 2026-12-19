"""Read-only StarLotus MARM for one explicitly authorized project at a time."""
import argparse
import json
import re
from pathlib import Path

ROUTES = ("auto", "exact", "semantic", "document", "relationship", "multi-hop")
STOP = set("a an about are by do does for from how in is it of on or that the to what which who why".split())


def terms(text):
    return set(re.findall(r"\w+", text.casefold())) - STOP


def contains(text, phrase):
    return bool(re.search(r"(?<!\w)" + re.escape(phrase.casefold()) + r"(?!\w)", text.casefold()))


def required(row, *keys):
    if not all(isinstance(row.get(k), str) and row[k].strip() for k in keys):
        raise ValueError("Missing text field in " + ", ".join(keys))


def validate(data, project):
    if not isinstance(data, dict) or not project.strip() or data.get("project") != project:
        raise ValueError("Project mismatch")
    rows = data.get("records")
    if not isinstance(rows, list) or len(rows) > 2000:
        raise ValueError("Expected at most 2000 records")
    ids = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("project") != project:
            raise ValueError("Every record must match the requested project")
        required(row, "id", "source", "kind", "text")
        key = row["id"].casefold()
        if key in ids:
            raise ValueError("Duplicate record ID")
        ids.add(key)
        if row["kind"] == "link":
            required(row, "subject", "predicate", "object")
        elif row["kind"] not in {"memory", "document"}:
            raise ValueError("Unsupported record kind")
        aliases = row.get("aliases", [])
        if not isinstance(aliases, list) or not all(isinstance(a, str) and a.strip() for a in aliases):
            raise ValueError("Expected a list of alternative phrases")
    return [row for row in rows if row.get("state") == "active"]


def choose(question, rows):
    if re.search(r"\b(multi[- ]hop|indirectly|owns? the .+ (?:used by|that)|owner of the)\b", question, re.I):
        return "multi-hop"
    if re.search(r"\b(connected to|depends? on|relationship|uses|does .+ use|owns?|owner)\b", question, re.I):
        return "relationship"
    if re.search(r"\b(document|docs?|guide|playbook|section|manual|runbook|file)\b", question, re.I):
        return "document"
    if any(contains(question, r["id"]) for r in rows) or re.search(r"\b[A-Z]+-\d+\b", question):
        return "exact"
    return "semantic"


def paths(links, start, depth, predicates):
    # Keep each route intact. Never splice together branches or walk a cycle.
    frontier = [(start.casefold(), [], {start.casefold()})]
    index = {}
    for link in links:
        index.setdefault(link["subject"].casefold(), []).append(link)
    for step in range(depth):
        following = []
        for entity, trail, seen in frontier:
            for link in index.get(entity, []):
                if predicates and predicates[step] != link["predicate"]:
                    continue
                target = link["object"].casefold()
                if target not in seen:
                    following.append((target, trail + [link], seen | {target}))
                if len(following) > 256:
                    raise ValueError("Narrow the graph or supply predicates")
        frontier = following
    return [trail for _, trail, _ in frontier]


def retrieve(data, project, question, *, route="auto", start=None, predicates=(),
             mode="auto", rank=None):
    """rank(question, active_memories) may supply ordered IDs from a trusted host."""
    if mode not in {"auto", "on", "watch", "off"} or route not in ROUTES:
        raise ValueError("Invalid mode or route")
    if mode in {"watch", "off"}:
        return {"status": mode, "evidence": []}
    if not question.strip() or len(question) > 2048:
        raise ValueError("A short question is required")
    rows = validate(data, project)
    if route == "auto":
        route = choose(question, rows)
    result = {"route": route, "status": "no_match", "evidence": []}
    if route in {"relationship", "multi-hop"}:
        links = [r for r in rows if r["kind"] == "link"]
        if not links:
            return dict(result, status="unavailable")
        depth = 1 if route == "relationship" else len(predicates) or 2
        if depth > 3 or (route == "multi-hop" and depth < 2) or (predicates and len(predicates) != depth):
            raise ValueError("Specify one predicate per hop, up to three")
        if not start:
            seeds = {r["subject"] for r in links if contains(question, r["subject"])}
            if len(seeds) != 1:
                return dict(result, status="need_start")
            start = seeds.pop()
        found = paths(links, start, depth, predicates)
        if found:
            result.update(status="ok", evidence=found[:5], more=len(found) > 5)
        return result
    if route == "exact":
        matches = [r for r in rows if contains(question, r["id"])]
    else:
        kind = "document" if route == "document" else "memory"
        pool = [r for r in rows if r["kind"] == kind]
        if route == "semantic" and rank is not None:
            by_id = {r["id"]: r for r in pool}
            matches = [by_id[k] for k in dict.fromkeys(rank(question, pool)) if k in by_id]
            result["ranking"] = "host"
        else:
            result["ranking"] = "local aliases and words"
            query = terms(question)
            if kind == "document":
                refs = re.findall(r"\bsection\s+\d+\b|[\w.-]+\.(?:md|txt|docx|pdf)\b", question, re.I)
                if refs:
                    pool = [r for r in pool if all(contains(" ".join([r["source"], *r.get("aliases", [])]), ref)
                                                   for ref in refs)]
                    query.update(terms(" ".join(refs)))

            def score(row):
                labels = [row["id"], *row.get("aliases", [])]
                if kind == "document":
                    labels.append(row["source"])
                return (any(contains(question, label) for label in labels),
                        len(query & terms(" ".join([row["text"], *labels]))))
            matches = sorted((r for r in pool if any(score(r))), key=score, reverse=True)
    if matches:
        result.update(status="ok", evidence=matches[:5], more=len(matches) > 5)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("question")
    parser.add_argument("--project", required=True)
    parser.add_argument("--route", choices=ROUTES, default="auto")
    parser.add_argument("--start")
    parser.add_argument("--predicate", action="append", default=[])
    parser.add_argument("--mode", choices=("auto", "on", "watch", "off"), default="auto")
    args = parser.parse_args()
    try:
        data = None
        if args.mode in {"auto", "on"}:
            if not args.file.is_file() or args.file.stat().st_size > 4_000_000:
                raise ValueError("Expected a regular JSON file up to 4 MB")
            data = json.loads(args.file.read_text(encoding="utf-8-sig"))
        print(json.dumps(retrieve(data, args.project, args.question, route=args.route,
                                  start=args.start, predicates=args.predicate, mode=args.mode), indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
