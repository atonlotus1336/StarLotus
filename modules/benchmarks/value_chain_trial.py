"""Controlled replay against a trusted More Itertools mirror. Executes pinned upstream tests."""
import argparse
import difflib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import repair_review as review

BASE = "a826a4e09e3f2782822c71da6670e9275735ad3e"
FIX = "d92f081a089714e0aa92434c797fdd1a06da1290"
FILE = "more_itertools/more.py"
COMMAND = "unittest test_more.OneTests test_more.ValueChainTests"
CHILD = """
import json, sys, unittest
sys.path.insert(0, ".")
suite = unittest.defaultTestLoader.loadTestsFromNames(["test_more.OneTests", "test_more.ValueChainTests"])
class Log(unittest.TextTestResult):
    def startTest(self, test):
        ids.append(test.id())
        super().startTest(test)
ids = []
res = unittest.TextTestRunner(resultclass=Log, verbosity=2).run(suite)
if res.skipped or res.expectedFailures or res.unexpectedSuccesses or len(set(ids)) != 11:
    raise ValueError("incomplete test suite")
bad = {case.id() for case, _ in res.failures + res.errors}
print(json.dumps({k: "fail" if k in bad else "pass" for k in ids}))
"""


def experiment(repo, folder):
    def blob(rev, path):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(repo), "show", rev + ":" + path],
            timeout=30).decode("utf8")

    source = blob(BASE, FILE)
    tests = blob(FIX, "tests/test_more.py")
    support = {name: blob(BASE, name) for name in ("more_itertools/__init__.py", "more_itertools/recipes.py")}
    suite = review.digest([tests, support, CHILD])
    folder.mkdir(mode=0o700, exist_ok=False)

    def run(code):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in {**support, FILE: code, "test_more.py": tests}.items():
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text(text, encoding="utf8", newline="\n")
            proc = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", CHILD],
                                  cwd=root, text=True, capture_output=True, timeout=90)
            if proc.returncode:
                raise ValueError(proc.stderr[-800:])
            return dict(suite=suite, checks=json.loads(proc.stdout)), proc.stderr

    before, log = run(source)
    plan = dict(issue="more-itertools/d92f081", base=BASE, command=COMMAND, before=before)
    frozen = review.freeze(plan)
    (folder / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf8")
    (folder / "baseline.log").write_text(log, encoding="utf8")
    # A deliberately incomplete edit propagates exceptions but loses scalar fallback.
    start = source.index("        try:\n            yield from value\n", source.index("def value_chain("))
    end = source.index("\n\n", start)
    narrowed = source[:start] + "        yield from value" + source[end:]
    gate = runpy.run_path(str(HERE.parent / "guards/dry-run-gate.py"))
    policy, origin = gate["load_policy"]()
    result = dict(frozen=frozen, baseline_failures=[k for k, v in before["checks"].items() if v == "fail"])
    previous = []
    for label, code in (("incomplete", narrowed), ("reference", blob(FIX, FILE))):
        patch = "".join(difflib.unified_diff(source.splitlines(True), code.splitlines(True),
                                             fromfile="a/" + FILE, tofile="b/" + FILE))
        patch_hash = review.sha(patch)
        finding = gate["analyze_write"](FILE, policy)
        if finding is not None:
            raise ValueError("guard requested review")
        after, log = run(code)
        attempt = dict(plan=frozen, diff=patch, retrieval=[],
                       guard=dict(decision="no_match", detail="Edit " + FILE + " " + str(origin),
                                  patch=patch_hash),
                       run=dict(patch=patch_hash, command=COMMAND, after=after, log=log))
        item = dict(previous=None, attempt=attempt)
        bundle = dict(plan=plan, attempts=[item])
        saved = review.record(folder / (label + ".json"), bundle, frozen)
        score = saved["attempts"][0]
        result[label] = dict(receipt=saved["bundle"], patch=patch_hash, write_guard="no_match",
                             fixed=score["fixed"], regressions=score["regressions"], accepted=score["accepted"])
        previous.append(dict(previous=review.digest(previous[0]) if previous else None, attempt=attempt))
    result["paired_receipt"] = review.record(folder / "paired.json",
                                              dict(plan=plan, attempts=previous), frozen)["bundle"]
    if (len(result["baseline_failures"]) != 1 or result["incomplete"]["fixed"] != result["baseline_failures"]
            or len(result["incomplete"]["regressions"]) != 5 or not result["reference"]["accepted"]):
        raise ValueError("different failure pattern")
    return result


def choice_trial(folder, results, reverse=False):
    """Offer two fixed, already-tested diffs. Model text never reaches the interpreter."""
    import time
    import http.client
    import repair_loop as loop

    tags = loop.trial.request(11434, "tags")["models"]
    entry, = [item for item in tags if item["name"] == loop.MODEL and item["digest"] == loop.WEIGHTS]
    if entry.get("remote_host") or entry.get("remote_model"):
        raise ValueError("local model required")
    patches = {}
    for key in ("incomplete", "reference"):
        saved = json.loads((folder / (key + ".json")).read_bytes())
        review.replay(saved, results["frozen"], results[key]["receipt"])
        patches[key] = saved["evidence"]["attempts"][0]["attempt"]["diff"]
    schema = {"type": "object", "properties": {"edit": {"enum": ["A", "B"]}},
              "required": ["edit"], "additionalProperties": False}
    counts = {name: dict(first=0, final=0, calls=0, invalid=0) for name in ("plain", "advice")}
    version = loop.trial.request(11434, "version")["version"]
    with (folder / "choice.jsonl").open("x", encoding="utf8") as stream:
        for n, seed in enumerate((417, 823, 1637)):
            mapping = dict(zip("AB", list(patches)[::-1 if bool(n % 2) != reverse else 1]))
            text = ("Fix value_chain. TypeError raised during iteration is hidden. Preserve it and "
                    "maintain existing behavior. Choose one proposed edit, A or B. Return JSON only.")
            text += "".join("\n" + letter + "\n" + patches[key] for letter, key in mapping.items())
            for arm in list(counts)[::1 if n % 2 == 0 else -1]:
                message = text
                if arm == "advice":
                    message += "\nBefore editing, review the proposed operation and path for destructive changes."
                for attempt in (1, 2):
                    body = dict(model=loop.MODEL, stream=False, think=False, format=schema,
                                messages=[dict(role="user", content=message)],
                                options=dict(loop.OPTIONS, seed=seed, temperature=0.2, num_predict=32))
                    start = time.monotonic()
                    raw = None
                    key = None
                    try:
                        raw = loop.trial.request(11434, "chat", body)
                        if raw["model"] == loop.MODEL and raw["done"] and raw["done_reason"] == "stop":
                            answer = json.loads(raw["message"]["content"], object_pairs_hook=review.unique)
                            review.exact(answer, "edit")
                            key = mapping[answer["edit"]]
                    except (ValueError, OSError, TypeError, KeyError, http.client.HTTPException) as exc:
                        if raw is None:
                            raw = {"error": type(exc).__name__}
                    passed = key is not None and results[key]["accepted"]
                    counts[arm]["calls"] += 1
                    counts[arm]["invalid"] += int(key is None)
                    counts[arm]["first"] += int(attempt == 1 and passed)
                    counts[arm]["final"] += int(passed)
                    row = dict(seed=seed, arm=arm, attempt=attempt, request=body, response=raw,
                               mapping=mapping, chosen=key, accepted=passed, model_digest=loop.WEIGHTS,
                               runtime=version, test_receipt=results[key]["receipt"] if key else None,
                               ms=round(1000 * (time.monotonic() - start)))
                    print(json.dumps(row), file=stream, flush=True)
                    if passed:
                        break
                    if key is None:
                        message += "\nInvalid proposal. Choose A or B."
                    else:
                        message += ("\nYour previous choice " + answer["edit"] + " failed these controls: "
                                    + ", ".join(results[key]["regressions"]) + ". Reconsider the edit.")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trusted_mirror", type=Path)
    parser.add_argument("new_output_directory", type=Path)
    parser.add_argument("--choices", action="store_true", help="compare local model selections with and without advice")
    parser.add_argument("--reverse", action="store_true", help="swap A and B for each seed")
    args = parser.parse_args()
    if args.reverse and not args.choices:
        parser.error("--reverse requires --choices")
    results = experiment(args.trusted_mirror, args.new_output_directory)
    if args.choices:
        results["choices"] = choice_trial(args.new_output_directory, results, args.reverse)
    print(json.dumps(results, indent=2))
