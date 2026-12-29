"""Build a common source corpus. Ranking never receives tests or reference changes."""
import ast
import json
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "marm"))
import catalog
import context
from index import Index, build
from holdout_select import digest

ARMS = ("stock", "keyword", "indexed", "automatic", "essentials")
RETRY = ("keyword", "essentials")


def spans(files, issue):
    """Compare the five selectors over identical 16-line passages."""
    text = {p: v.decode("utf8") for p, v in sorted(files.items()) if p.endswith(".py")}
    lines = {p: s.splitlines() for p, s in text.items()}
    locations, records, symbols = {}, [], {}
    for path, src in text.items():
        symbols[path] = [(n.lineno, n.end_lineno, n.name) for n in ast.walk(ast.parse(src))
                         if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        for offset in range(0, len(lines[path]), 16):
            body = "\n".join(lines[path][offset:offset+16])
            if not body.strip():
                continue
            key = "source-" + str(len(records))
            locations[key] = path, offset
            records.append(dict(id=key, source=path, text=body, project="study", kind="document",
                                aliases=[path], state="active"))
    by_start = {v: k for k, v in locations.items()}
    definitions, links = {}, []
    for row in catalog.catalog("study", text):
        if row["kind"] == "document":
            path, line = row["source"].rsplit("#L", 1)
            definitions[row["id"]] = by_start.get((path, (int(line)-1)//16*16))
        else:
            links.append(row)
    edges = set()
    for link in links:
        a, b = (definitions.get(link[field]) for field in ("subject", "object"))
        if a and b and a != b and (a, b) not in edges:
            edges.add((a, b))
            records.append(dict(link, subject=a, object=b))
    query = " ".join(re.findall(r"\w+", issue)[:32])
    terms = set(query.casefold().split())
    scores = {r["id"]: len(terms.intersection(re.findall(r"\w+", r["text"].casefold())))
              for r in records if r["kind"] == "document"}
    orders = dict(stock=list(dict.fromkeys(next(k for k, v in locations.items() if v[0] == p)
                                           for p in dict.fromkeys(v[0] for v in locations.values()))),
                  keyword=sorted(scores, key=scores.get, reverse=True))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "records.jsonl"
        db = path.with_suffix(".db")
        path.write_text("".join(json.dumps(r)+"\n" for r in records), encoding="utf8")
        build(db, "study", [path])
        index = Index(db, "study")
        orders["indexed"] = [r["id"] for r in index.search(query) if r["id"] in locations]
        for arm, select in (("automatic", context.contextualize), ("essentials", catalog.decision)):
            orders[arm] = [r["id"] for r in select(index, issue)["evidence"] if r["id"] in locations]
    # All arms retain one ordinary keyword lookup and the same fallback if short.
    result = {}
    for arm, order in orders.items():
        chosen = list(dict.fromkeys(orders["keyword"][:1] + order + orders["keyword"]))[:3]
        trace, source = [], []
        for key in chosen:
            path, offset = locations[key]
            block = [path]
            for line in lines[path][offset:offset+16]:
                label = f"{offset+len(block)}|{line}"
                if len("\n".join(block + [label])) > 710:
                    break
                block.append(label)
            if len(block) == 1:
                continue
            end = offset + len(block) - 1
            names = sorted({name for a,b,name in symbols[path] if a <= end and b > offset})
            trace.append(dict(path=path, start=offset+1, end=end, sha=digest(files[path]),
                              symbols=names, linked=any((other, key) in edges or (key, other) in edges
                                                        for other in chosen if other != key)))
            source.append("\n".join(block))
        if not trace:
            raise ValueError("no displayable evidence")
        result[arm] = dict(trace=trace, source="\n\n".join(source))
    return result


def shown(files, trace):
    result = {}
    for r in trace:
        p, a, b = r["path"], r["start"], r["end"]
        if (p not in files or digest(files[p]) != r["sha"] or not p.endswith(".py")
                or "tests" in Path(p).parts or not 1 <= a <= b <= len(files[p].decode().splitlines())):
            raise ValueError("stale or invalid citation")
        result.setdefault(p, set()).update(range(a, b+1))
    return result
