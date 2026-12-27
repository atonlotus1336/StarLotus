"""Capture paired, one-shot local model edits without giving it any test results."""
import argparse
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import history
import repair_trial as trial
from holdout_select import digest, fingerprint, tree

ARMS = ("keyword", "indexed")
WEIGHTS = "8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7"
OPTIONS = dict(seed=410, temperature=0, num_ctx=4096, num_predict=112, num_thread=4)
MODEL = "qwen3:1.7b"
FORMAT = dict(type="object", properties={"line": {"type": "integer"}, "replacement": {"type": "string"}},
              required=["line", "replacement"], additionalProperties=False)


def windows(files, issue):
    history.build, history.Index = trial.build, trial.Index
    chunks, docs = {}, {}
    for path in sorted(files):
        if path.startswith("tests/") or not path.endswith(".py"):
            continue
        lines = files[path].decode("utf8").splitlines()
        for start in range(0, len(lines), 18):
            part = lines[start:start + 18]
            key = f"{path}:{start + 1:06}"
            docs[key] = " ".join(history.terms(path + "\n" + "\n".join(part)))
            chunks[key] = (path, start, part)
    query = " ".join(history.terms(issue)[:32])
    return chunks, dict(zip(ARMS, history.rank(docs, query)))


def prompt(issue, chunks, keys):
    labels, blocks = {}, []
    for key in keys[:3]:
        path, start, lines = chunks[key]
        block = [path]
        for i, line in enumerate(lines):
            label = len(labels) + 1
            labels[label] = (path, start + i)
            block.append(f"{label}|{line[:125]}")
        blocks.append("\n".join(block))
    return ("Fix this Python issue: " + issue +
            "\nChoose ONE numbered source line to replace. Give its number before | and the corrected "
            "Python code only in replacement. The existing indentation is added automatically. "
            "You may insert up to three lines. Keep unrelated behavior unchanged. Return JSON.\n\n"
            + "\n\n".join(blocks)), labels


def selected(frozen):
    return [r for r in json.loads(frozen) if not (r["repo"] == "werkzeug" and
            r["issue"] in {"validate base64", "validate host port", "use base64 instead of hex",
                           "disallow range -0", "fix boolean logic for external url"})]


def capture(root):
    info = trial.request(11434, "tags")
    if not any(m["name"] == MODEL and m["digest"] == WEIGHTS for m in info["models"]):
        raise ValueError("missing pinned local model")
    frozen = (root / "freeze.json").read_bytes()
    # Exclude ambiguous validation and encoding tasks before any inference.
    jobs = selected(frozen)
    if len({j["fix"] for j in jobs}) != len(jobs):
        raise ValueError("duplicate task")
    plan = dict(freeze=digest(frozen), model=MODEL, digest=WEIGHTS, options=OPTIONS,
                runtime=trial.request(11434, "version"), arms=list(ARMS), tasks=len(jobs),
                runner=digest(Path(__file__).read_bytes()))
    folder = root / "captures"
    folder.mkdir(exist_ok=True)
    marker = root / "plan.json"
    if marker.exists():
        if json.loads(marker.read_text()) != plan:
            raise ValueError("plan changed")
    else:
        marker.write_text(json.dumps(plan, indent=2))
    for i, job in enumerate(jobs):
        files = tree(root, job)
        if fingerprint(files) != job["inputs"]:
            raise ValueError("changed input")
        chunks, rankings = windows(files, job["issue"])
        for arm in (ARMS if i % 2 == 0 else ARMS[::-1]):
            dest = folder / (job["fix"] + "." + arm + ".json")
            if dest.exists():
                continue
            message, _ = prompt(job["issue"], chunks, rankings[arm])
            params = dict(model=MODEL, options=OPTIONS, format=FORMAT, think=False, stream=False,
                          messages=[{"role": "user", "content": message}])
            start = time.monotonic()
            response = trial.request(11434, "chat", params)
            if response.get("model") != MODEL or not response.get("done"):
                raise ValueError("model response incomplete")
            record = dict(fix=job["fix"], arm=arm, keys=rankings[arm][:3], prompt=digest(message.encode()),
                          reply=response["message"]["content"], stop=response.get("done_reason"),
                          ms=round(1000 * (time.monotonic() - start)), tokens=response["eval_count"],
                          input_tokens=response["prompt_eval_count"])
            with dest.open("x") as out:
                json.dump(record, out)
            print(i + 1, job["repo"], arm, record["ms"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    capture(cli.parse_args().root.resolve())
