"""Create cited symbol records and conservative static call links from selected Python files."""
import ast
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path
import re

from context import MAX_BYTES, contextualize, encoded, expand_passages


def catalog(project, files):
    names = defaultdict(set)
    definitions = {}
    for path, source in sorted(files.items()):
        if not path.endswith(".py") or Path(path).is_absolute() or ".." in Path(path).parts:
            raise ValueError("expected explicit relative Python paths")
        module = ".".join(re.sub(r"\W", "_", p) for p in Path(path).with_suffix("").parts)
        parsed = ast.parse(source, filename=path)
        lines = source.splitlines()

        def collect(nodes, scope):
            for node in nodes:
                if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                key = scope + "." + node.name
                if key in definitions:
                    continue
                names[node.name].add(key)
                calls = {ast.unparse(n.func) for n in ast.walk(node) if isinstance(n, ast.Call)
                         and isinstance(n.func, (ast.Name, ast.Attribute))}
                text = "\n".join(lines[node.lineno-1:node.end_lineno])[:720]
                definitions[key] = (path + "#L" + str(node.lineno), text, calls)
                if isinstance(node, ast.ClassDef):
                    collect(node.body, key)
        collect(parsed.body, module)
    records = []
    for key, (source, text, calls) in definitions.items():
        records.append(dict(id=key, kind="document", state="active", project=project,
                            source=source, text=text, aliases=[key.replace("_", " ")]))
        for call in sorted(calls):
            target = None
            if call.startswith("self.") and call.count(".") == 1:
                target = key.rsplit(".", 1)[0] + call[4:]
            elif call.isidentifier() and len(names[call]) == 1:
                target = next(iter(names[call]))
            if target not in definitions or target == key:
                continue
            rel = "tests" if key.split(".")[-1].startswith("test_") else "calls"
            records.append(dict(id="dep-" + str(len(records)), kind="link", state="active",
                                source=source, project=project, subject=key, predicate=rel,
                                object=target, text=f"Possible static dependency: {key} {rel} {target}"))
    return records


def decision(index, prompt):
    result = contextualize(index, prompt, compact=True)
    if not result["evidence"] or prompt.lstrip().lower().startswith(("[symbol:", "[behavior]")):
        return result
    seen = {item["id"].casefold() for item in result["evidence"]}
    with closing(index.open()) as db:
        for key in sorted(seen):
            for src, dst in db.execute("""SELECT src,dst FROM edges
                    WHERE (src=? OR dst=?) AND rel IN ('calls','tests')
                    ORDER BY rel DESC,id LIMIT 8""", (key, key)):
                other = src if dst == key else dst
                if other in seen or not db.execute("SELECT 1 FROM docs WHERE id=?", (other,)).fetchone():
                    continue
                candidate = index.evidence(db, other)
                full = result["evidence"] + [candidate]
                if len(full) <= 4 and len(encoded(full)) <= MAX_BYTES:
                    result["evidence"] = full
                    result["evidence_bytes"] = len(encoded(full))
                    seen.add(other)
    return expand_passages(index, result)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project")
    cli.add_argument("files", nargs="+")
    options = cli.parse_args()
    root = Path.cwd().resolve()
    selected = {}
    for file in options.files:
        path = Path(file)
        if (path.is_symlink() or not path.resolve().is_relative_to(root)
                or path.stat().st_size > 1_000_000 or path.is_absolute()):
            cli.error("expected small regular files inside this workspace")
        selected[path.as_posix()] = path.read_text(encoding="utf8")
    for record in catalog(options.project, selected):
        print(json.dumps(record))
