"""Join cited passages to typed MARM paths for one authorized project."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MARM = HERE.parent / "marm"
sys.path.insert(0, str(MARM))
from marm import contains, required, retrieve, validate

# Use the connector from this pack, never a connector selected by a data file.
spec = importlib.util.spec_from_file_location("graph_library", MARM / "connect.py")
connector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(connector)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def objects(value):
    check(isinstance(value, list) and len(value) <= 2000 and
          all(isinstance(row, dict) for row in value), "Expected a list of records")
    return value


def ontology_index(schema, project):
    check(isinstance(schema, dict) and schema.get("project") == project, "Ontology scope mismatch")
    entities, names, relations = {}, {}, {}
    for row in objects(schema.get("entities")):
        required(row, "id", "name", "type", "source")
        key = row["id"]
        check(key not in entities, "Duplicate entity ID")
        aliases = row.get("aliases", [])
        check(isinstance(aliases, list), "Invalid aliases")
        for label in (key, row["name"], *aliases):
            check(isinstance(label, str) and label.strip(), "Empty alias")
            token = label.strip().casefold()
            check(names.setdefault(token, key) == key, "Ambiguous name or alias")
        entities[key] = {k: row[k] for k in ("id", "name", "type", "source")}
    for row in objects(schema.get("relations")):
        required(row, "predicate", "from", "to", "source")
        check(row["predicate"] not in relations, "Duplicate relation")
        relations[row["predicate"]] = row

    def resolve(label):
        check(isinstance(label, str), "Missing entity reference")
        key = names.get(label.strip().casefold())
        check(key in entities, "Unknown entity reference")
        return key

    return entities, relations, resolve


def passages(schema, project, question, library, rag, resolve):
    """Retrieve documents only. Retrieved text cannot add a graph edge."""
    rows, missing = [], []
    if library is not None:
        check(library.project == project, "Document scope mismatch")
        mapping = schema.get("documents", {})
        check(isinstance(mapping, dict), "Expected a document map")
        for row in validate(library.refresh(), project):
            check(row["kind"] == "document", "Keep links in the approved record file")
            filename = row["id"].rsplit(":", 1)[0]
            rows.append(dict(row, entity=resolve(mapping.get(filename)), origin="local"))
    if rag is not None:
        try:
            result = rag(project, question)
        except (TimeoutError, ConnectionError):
            return rows, ["retrieval service"]
        check(isinstance(result, dict) and result.get("project") == project and
              result.get("question") == question, "Retrieval scope or question mismatch")
        missing = result.get("missing_sources", [])
        check(isinstance(missing, list) and all(isinstance(x, str) and x.strip() for x in missing),
              "Invalid source report")
        status = result.get("status")
        check((status == "ok" and not missing) or
              (status in ("partial", "unavailable") and missing), "Missing retrieval coverage")
        remote = validate(result, project)
        check(status != "unavailable" or not remote, "Unavailable source returned evidence")
        for row in remote:
            check(row["kind"] == "document" and len(row["text"]) <= 4096,
                  "Expected short document passages only")
            rows.append(dict(row, entity=resolve(row.get("entity")), origin="rag"))
    return rows, missing


def answer(schema, data, project, question, predicates, *, library=None, rag=None,
           topic=None, mode="auto"):
    """rag(project, question) is an optional host-supplied, access-checked reader."""
    result = dict(status=mode, answer=None, passages=[], steps=[], missing_sources=[])
    if mode in ("off", "watch"):
        return result
    check(mode in ("auto", "on") and isinstance(project, str) and project.strip(),
          "Invalid project or mode")
    check(isinstance(question, str) and 0 < len(question.strip()) <= 2048,
          "Choose a short question")
    check(isinstance(predicates, (list, tuple)) and 1 <= len(predicates) <= 3 and
          all(isinstance(p, str) for p in predicates), "Choose one to three relations")
    if topic is not None:
        check(isinstance(topic, str) and topic.strip() and contains(question, topic),
              "Topic must be a phrase from the question")
    entities, relations, resolve = ontology_index(schema, project)
    check(all(p in relations for p in predicates), "Unknown relation")
    for first, second in zip(predicates, predicates[1:]):
        check(relations[first]["to"] == relations[second]["from"], "Incompatible path")
    links, docs = [], []
    for row in validate(data, project):
        if row["kind"] == "document" and "entity" in row:
            docs.append(dict(row, entity=resolve(row["entity"]), origin="marm"))
        if row["kind"] != "link" or row["predicate"] not in predicates:
            continue
        rule = relations[row["predicate"]]
        start, end = resolve(row["subject"]), resolve(row["object"])
        check((entities[start]["type"], entities[end]["type"]) == (rule["from"], rule["to"]),
              "Link violates ontology")
        links.append(dict(row, subject=start, object=end, original_subject=row["subject"],
                          original_object=row["object"]))

    selected, missing = passages(schema, project, question, library, rag, resolve)
    result["missing_sources"] = missing
    docs.extend(selected)
    validate(dict(project=project, records=docs + links), project)
    docs = [d for d in docs if entities[d["entity"]]["type"] == relations[predicates[0]]["from"]
            and (topic is None or contains(d["text"], topic))]
    found = retrieve(dict(project=project, records=docs), project, question, route="document")
    result["passages"] = [{k: row[k] for k in ("id", "source", "text", "entity", "origin")}
                          for row in found["evidence"]]
    starts = {p["entity"] for p in result["passages"]}
    if missing:
        return dict(result, status="partial", gap="incomplete retrieval")
    if not starts:
        return dict(result, status="missing_document", gap="No matching cited passage")
    if len(starts) > 1 or found.get("more"):
        return dict(result, status="ambiguous", gap="Narrow the document search")
    current = starts.pop()
    seen = {current}
    for predicate in predicates:
        rule = relations[predicate]
        hop = retrieve(dict(project=project, records=links), project, question,
                       route="relationship", start=current, predicates=[predicate])
        edges = [path[0] for path in hop["evidence"]]
        gap = dict(entity=entities[current], predicate=predicate, rule=rule["source"])
        if not edges:
            return dict(result, status="missing_link", gap=gap)
        if len({edge["object"] for edge in edges}) != 1 or hop.get("more"):
            return dict(result, status="ambiguous", gap=gap)
        target = edges[0]["object"]
        if target in seen:
            return dict(result, status="cycle", gap=gap)
        citations = [{k: edge[k] for k in ("id", "source", "original_subject", "original_object")}
                     for edge in edges]
        result["steps"].append(dict(subject=entities[current], predicate=predicate,
                                    object=entities[target], rule=rule["source"], records=citations))
        seen.add(target)
        current = target
    return dict(result, status="ok", answer=entities[current])


def read_json(file):
    def distinct(pairs):
        out = dict(pairs)
        check(len(out) == len(pairs), "Duplicate JSON field")
        return out
    return json.loads(connector.source(file).decode("utf-8-sig"), object_pairs_hook=distinct)


def demo(missing=False):
    data = read_json(MARM / "example.json")
    if missing:
        data["records"] = [r for r in data["records"] if r["id"] != "G2"]
    return answer(read_json(HERE / "ontology.json"), data, "Fern",
                  "Who owns the service behind order exports?", ["uses", "owned_by"],
                  library=connector.Library(HERE, "Fern", ["handbook.md"]), topic="order exports")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--demo", choices=["complete", "missing"])
    parser.add_argument("--mode", choices=["auto", "on", "watch", "off"], default="auto")
    parser.add_argument("--project")
    parser.add_argument("--ontology", type=Path)
    parser.add_argument("--records", type=Path)
    parser.add_argument("--file", action="append", default=[], help="One filename beside the ontology")
    parser.add_argument("--rag", type=Path, help="An authorized response for this question")
    parser.add_argument("--question")
    parser.add_argument("--topic")
    parser.add_argument("--predicate", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        if args.mode in ("watch", "off"):
            result = answer(None, None, None, None, [], mode=args.mode)
        elif args.self_test:
            good, gap = demo(), demo(True)
            check(good["status"] == "ok" and good["answer"]["id"] == "T-04"
                  and gap["status"] == "missing_link" and gap["answer"] is None
                  and gap["gap"]["predicate"] == "owned_by", "Graph self-test failed")
            print("PASS")
            return 0
        elif args.demo:
            result = demo(args.demo == "missing")
        else:
            check(args.project and args.ontology and args.records and args.question,
                  "Supply --project, --ontology, --records and --question")
            library = (connector.Library(args.ontology.parent, args.project, args.file)
                       if args.file else None)
            result = answer(read_json(args.ontology), read_json(args.records), args.project,
                            args.question, args.predicate, topic=args.topic, library=library,
                            rag=(lambda project, question: read_json(args.rag)) if args.rag else None,
                            mode=args.mode)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] in ("ok", "watch", "off") else 1
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
