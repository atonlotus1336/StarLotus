"""Verify captures and test the proposed edits in the same sandbox as calibration."""
import argparse
import ast
import difflib
from collections import Counter
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import holdout_runner as runner
from holdout_select import digest, fingerprint, run, tree


def classify(before, after):
    if not after or set(before) != set(after):
        return dict(status="unscored", regressions=None, fixed=None)
    fixed = sum(v == "fail" and after[k] == "pass" for k, v in before.items())
    regressions = sum(v == "pass" and after[k] != "pass" for k, v in before.items())
    clean = all(after[k] == ("skip" if v == "skip" else "pass") for k, v in before.items())
    return dict(status="success" if clean else "regression" if regressions else "unsolved",
                regressions=regressions, fixed=fixed)


def proposal(files, labels, reply):
    try:
        obj = json.loads(reply)
        if set(obj) != {"line", "replacement"} or type(obj["line"]) is not int:
            return "invalid"
        path, idx = labels[obj["line"]]
        code = obj["replacement"]
        if not isinstance(code, str) or not code.strip() or len(code) > 420 or len(code.splitlines()) > 3:
            return "invalid"
        if re.search(r"\b(import|exec|eval|compile|breakpoint|open|os|sys|subprocess|pytest|"
                     r"shutil|socket|globals|locals|builtins|ctypes|write_text|write_bytes|unlink|"
                     r"getattr|setattr|delattr|input|exit|quit|__\w+__)\b", code):
            return "restricted"
        lines = files[path].decode().splitlines(keepends=True)
        old = lines[idx]
        indent = old[:len(old) - len(old.lstrip(" \t"))]
        lines[idx] = "".join(indent + line.rstrip() + "\n" for line in code.strip().splitlines())
        new = "".join(lines)
        if new.encode() == files[path]:
            return "unchanged"
        src = ast.parse(files[path])
        dst = ast.parse(new)
        # Only call names already present in this file. The sandbox remains mandatory.
        def calls(parsed):
            return {ast.unparse(n.func) for n in ast.walk(parsed) if isinstance(n, ast.Call)}
        if calls(dst) - calls(src):
            return "restricted"
        return path, new.encode()
    except (ValueError, KeyError, TypeError, IndexError, SyntaxError, RecursionError):
        return "invalid"


def summary(rows):
    counts = {}
    for arm in runner.ARMS:
        records = [r[arm] for r in rows]
        counts[arm] = dict(status=dict(Counter(r["status"] for r in records)),
                           target_retrieved=sum(r["hit"] for r in records),
                           anchor_retrieved=sum(r["anchor"] for r in records),
                           target_edited=sum(r.get("on_target", False) for r in records),
                           input_tokens=sum(r["input_tokens"] for r in records),
                           output_tokens=sum(r["tokens"] for r in records))
    for field in ("hit", "anchor", "success"):
        paired = Counter()
        for row in rows:
            a, b = (row[k][field] if field != "success" else row[k]["status"] == "success"
                    for k in runner.ARMS)
            paired["both" if a and b else "keyword" if a else "indexed" if b else "neither"] += 1
        counts[field] = dict(paired)
    return counts


def evaluate(root):
    frozen = (root / "freeze.json").read_bytes()
    plan = json.loads((root / "plan.json").read_text())
    jobs = runner.selected(frozen)
    if (digest(frozen) != plan["freeze"] or digest(Path(runner.__file__).read_bytes()) != plan["runner"]
            or len(jobs) != plan["tasks"] or plan["digest"] != runner.WEIGHTS
            or plan["options"] != runner.OPTIONS or plan["arms"] != list(runner.ARMS)):
        raise ValueError("plan changed")
    rows = []
    logs = root / "scoring"
    logs.mkdir(exist_ok=True)
    for job in jobs:
        before = job["before"]
        files = tree(root, job)
        if fingerprint(files) != job["inputs"]:
            raise ValueError("changed candidate")
        chunks, rankings = runner.windows(files, job["issue"])
        target = job["target"]
        base = files.get(target, b"").splitlines()
        reference = tree(root, job, True)
        if fingerprint(reference) != job["reference"]:
            raise ValueError("changed reference")
        comparison = difflib.SequenceMatcher(None, base, reference.get(target, b"").splitlines(),
                                            autojunk=False)
        anchors = {line for op, i, j, _, _ in comparison.get_opcodes() if op != "equal"
                   for line in (range(i, j) if i < j else [max(0, i - 1)])}
        entry = {k: v for k, v in job.items() if k != "before"}
        entry["baseline"] = dict(Counter(before.values()))
        for arm in runner.ARMS:
            name = job["fix"] + "." + arm
            record = json.loads((root / "captures" / (name + ".json")).read_text())
            prompt, labels = runner.prompt(job["issue"], chunks, rankings[arm])
            if (record["fix"] != job["fix"] or record["arm"] != arm or
                    record["keys"] != rankings[arm][:3] or digest(prompt.encode()) != record["prompt"]):
                raise ValueError("capture mismatch")
            result = {k: record[k] for k in ("input_tokens", "tokens", "ms", "stop", "prompt")}
            entry[arm] = result
            result.update(reply=digest(record["reply"].encode()),
                          hit=any(chunks[k][0] == job["target"] for k in record["keys"]))
            result["anchor"] = any(path == target and line in anchors for path, line in labels.values())
            change = proposal(files, labels, record["reply"])
            if isinstance(change, str):
                result["status"] = change
                continue
            path, patch = change
            result.update(on_target=path == job["target"], edited=path, patch=digest(patch))
            observed = run(root, job, {**files, path: patch}, logs / (name + ".log"))
            result.update(classify(before, observed))
        rows.append(entry)
        print(len(rows), entry["repo"], *(entry[k]["status"] for k in runner.ARMS), flush=True)
    return dict(plan=plan, packages=(root / "packages.txt").read_text().splitlines(),
                counts=summary(rows), cases=rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    root = cli.parse_args().root.resolve()
    report = evaluate(root)
    print(json.dumps(report["counts"], indent=2))
    with (root / "results.json").open("x") as out:
        json.dump(report, out, indent=2)
        out.write("\n")
