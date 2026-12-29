"""Prepare historical package repairs from reviewed mirrors. No model calls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import re
import tarfile

from holdout_select import git, fingerprint, run

# Keep the screen narrow. Human review is still required before running source.
SKIP = re.compile(r"\b(typos?|docs?|refactor|lint|deprecat\w*|typing|bump|release|translations?|"
                  r"security|cve|dos|redos|xss|exploit|attack|injection|vulnerability|traversal|"
                  r"auth\w*|password|secrets?|sandbox|pickle|crypto\w*|untrusted|malicious)\b", re.I)


def candidates(root, repo, head, package):
    if (not re.fullmatch(r"[A-Za-z0-9_-]+", repo) or not re.fullmatch("[a-f0-9]{40}", head)
            or not re.fullmatch(r"(?:src/)?[a-zA-Z_]\w*/", package)):
        raise ValueError("invalid mirror specification")
    history = git(root, repo, "log", "--max-count=900", "--no-merges", "--no-renames",
                  "--format=@@%H%x09%P%x09%s", "--numstat", head).decode(errors="replace")
    for part in history.split("@@")[1:]:
        lines = part.splitlines()
        parts = lines[0].split("\t", 2) if lines else []
        if len(parts) != 3:
            continue
        fix, base, title = parts
        if (not re.fullmatch("[a-f0-9]{40}", base) or SKIP.search(title)
                or not 12 <= len(title) <= 180 or not re.search(
                    r"\b(fix\w*|avoid|wrong|incorrect\w*|prevent|handle|fail\w*|bug|respect|preserve|support|allow)\b", title, re.I)):
            continue
        stats = [s.split("\t") for s in lines[1:] if s.count("\t") == 2]
        source = [(a,b,p) for a,b,p in stats if p.startswith(package) and p.endswith(".py")]
        tests = [p for a,b,p in stats if re.fullmatch(r"tests/(?:\w+/)*test_\w+\.py", p)
                 and a.isdigit() and int(a)]
        if (not 1 <= len(source) <= 2 or len(tests) != 1
                or not all(a.isdigit() and b.isdigit() for a,b,_ in source)
                or not 1 <= sum(int(a)+int(b) for a,b,_ in source) <= 65):
            continue
        yield dict(repo=repo, base=base, fix=fix, package=package, test=tests[0],
                   targets=sorted(p for _,_,p in source), issue=title)


def checkout(root, row, revision, directory):
    if (not re.fullmatch(r"[A-Za-z0-9_-]+", row["repo"])
            or not re.fullmatch(r"(?:src/)?[a-zA-Z_]\w*/", row["package"])
            or directory not in (row["package"], "tests/")
            or not re.fullmatch(r"tests/(?:\w+/)*test_\w+\.py", row["test"])):
        raise ValueError("invalid mirror or test path")
    if revision not in (row["base"], row["fix"]) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("bad revision")
    data = git(root, row["repo"], "archive", "--format=tar", revision, "--", directory)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for item in archive:
            if not item.isfile():
                continue
            path = item.name
            if (not path.startswith(directory) or path.startswith("/") or ".." in path.split("/") or "\\" in path
                    or item.size > 4_000_000 or path in files):
                raise ValueError("unsafe or oversized source")
            files[path] = archive.extractfile(item).read()
    # Build-only version modules and upstream pytest path helpers. Never grade a
    # changed helper as the repair. Test helpers use the same revision as their suite.
    if directory in ("src/humanize/", "src/prettytable/"):
        files.setdefault(directory + "_version.py", b'__version__ = "0.0.0"\n')
    if directory == "tests/" and row["package"] == "src/semver/":
        available = git(root, row["repo"], "ls-tree", "-r", "--name-only", revision).splitlines()
        for name in ("coerce.py", "semverwithvprefix.py"):
            path = "docs/advanced/" + name
            if path.encode() in available:
                files["tests/" + name] = git(root, row["repo"], "show", revision + ":" + path)
    return files


def material(root, row):
    source = checkout(root, row, row["base"], row["package"])
    visible = checkout(root, row, row["base"], "tests/")
    hidden = checkout(root, row, row["fix"], "tests/")
    return source, visible, hidden


def calibrate(root, row):
    source, visible, hidden = material(root, row)
    if (row["test"] not in visible or not set(row["targets"]) <= source.keys()
            or visible[row["test"]] == hidden[row["test"]]):
        return
    before = run(root, row, {**source, **hidden})
    if not before or not {"pass", "fail"} <= set(before.values()):
        return
    controls = run(root, row, {**source, **visible})
    if not controls or "pass" not in controls.values() or "fail" in controls.values():
        return
    reference = checkout(root, row, row["fix"], row["package"])
    expected = {k: "skip" if v == "skip" else "pass" for k,v in before.items()}
    if (run(root, row, {**reference, **hidden}) != expected or
            run(root, row, {**reference, **visible}) != controls):
        return
    return dict(row, before=before, controls=controls, source_hash=fingerprint(source),
                visible_hash=fingerprint(visible), hidden_hash=fingerprint(hidden),
                reference_hash=fingerprint(reference))


def prepare(root, rows, limit):
    if not 1 <= limit <= 100 or len({r["fix"] for r in rows}) != len(rows):
        raise ValueError("invalid quota or duplicate revision")
    with ThreadPoolExecutor(max_workers=2) as pool:
        accepted = []
        for start in range(0, len(rows), 2):
            for item in pool.map(lambda row: calibrate(root, row), rows[start:start+2]):
                if item:
                    accepted.append(item)
                    print(item["repo"], item["fix"][:10], len(accepted), flush=True)
                if len(accepted) == limit:
                    return accepted
        return accepted


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("mirrors", type=Path)
    cli.add_argument("--reviewed", type=Path)
    cli.add_argument("--limit", type=int, default=30)
    args = cli.parse_args()
    projects = json.loads(args.mirrors.read_bytes())
    groups = [list(candidates(args.root, *entry)) for entry in projects]
    inventory = {r["fix"]: r for group in groups for r in group}
    if not args.reviewed:
        for r in inventory.values():
            print(r["repo"], r["fix"], r["issue"])
    else:
        # Only accept IDs from the local inventory, never caller-supplied paths or commands.
        rows = [inventory[key] for key in json.loads(args.reviewed.read_bytes())]
        results = prepare(args.root, rows, args.limit)
        with (args.root / "cases.json").open("x", encoding="utf8") as out:
            json.dump(results, out, sort_keys=True)
