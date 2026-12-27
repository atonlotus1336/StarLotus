"""Freeze real public changes using only base/reference tests before inference (Linux)."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PROJECTS = {
    "attrs": ("python-attrs/attrs", "bc28ba9b990378ae74de9243aba5adcad562f9f7", "src/attr/"),
    "flask": ("pallets/flask", "49943b5a94413a530761350f04e896f76e8d620e", "src/flask/"),
    "jinja": ("pallets/jinja", "b09c8735acaa4c2672efd24a254c417c161c0ded", "src/jinja2/"),
    "rich": ("Textualize/rich", "7d1483398facc2a90e7dd247cf5a355980fb2d97", "rich/"),
    "werkzeug": ("pallets/werkzeug", "48d43973bb934b4dd918a071f88c59deea84fdf0", "src/werkzeug/"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(root, name, *args):
    repo = root / "mirrors" / (name + ".git")
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args], timeout=90)


def candidates(root, name):
    _, head, prefix = PROJECTS[name]
    log = git(root, name, "log", "--max-count=1150", "--no-merges", "--no-renames",
              "--format=@@%H%x09%P%x09%s", "--numstat", head).decode(errors="replace")
    for entry in log.split("@@")[1:]:
        lines = entry.splitlines()
        parts = lines[0].split("\t", 2)
        if len(parts) != 3:
            continue
        fix, base, title = parts
        title = re.sub(r"\s*\(#\d+\)\s*$", "", title).strip()
        if not re.fullmatch("[0-9a-f]{40}", base) or not 12 <= len(title) <= 200:
            continue
        if re.search(r"\b(typos?|docs?|docstrings?|changelog|refactor|lint|deprecat\w*|typing|"
                     r"trusted_hosts|csrf|credentials|untrusted|escape|escaping|security|cve|xss|exploit|malicious|attack|injection|vulnerability|traversal|"
                     r"denial|redirect|cookie|auth\w*|password|secret|sandbox|pickle|crypto\w*)\b", title, re.I):
            continue
        files = [s.split("\t") for s in lines[1:] if s.count("\t") == 2]
        impl = [(a, b, f) for a, b, f in files if f.startswith(prefix) and f.endswith(".py")]
        tests = [f for a, b, f in files if f.startswith("tests/") and "/test_" in f
                 and f.endswith(".py") and a.isdigit() and int(a) > 0]
        if len(impl) != 1 or len(tests) != 1:
            continue
        a, b, target = impl[0]
        if not a.isdigit() or not b.isdigit() or not 1 <= int(a) + int(b) <= 24:
            continue
        if not re.fullmatch(r"[\w./-]+", tests[0]) or ".." in tests[0]:
            continue
        yield dict(repo=name, base=base, fix=fix, issue=title, test=tests[0], target=target)


def tree(root, row, reference=False):
    name = row["repo"]
    # Both sides use the same test tree. Only the package revision changes.
    docs = {}
    for rev, path in ((row["fix"], "tests"), (row["fix"] if reference else row["base"], PROJECTS[name][2])):
        raw = git(root, name, "archive", "--format=tar", rev, "--", path)
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            for obj in archive:
                if (obj.isfile() and not obj.name.startswith("/") and ".." not in Path(obj.name).parts
                        and obj.size <= 4_000_000):
                    docs[obj.name] = archive.extractfile(obj).read()
    return docs


def fingerprint(files):
    return digest(json.dumps({k: digest(v) for k, v in files.items()}, sort_keys=True).encode())


def run(root, row, files, log=None):
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        box = Path(tmp)
        for name, data in files.items():
            p = box / "code" / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        command = ["timeout", "-k", "2", "25", "unshare", "-Urnmpf", "--kill-child",
                   "bash", str(HERE / "holdout_sandbox.sh"), str(box), str(root / "env"), row["test"]]
        child = subprocess.run(command, capture_output=True)
        if log:
            log.write_bytes(child.stdout[-64000:] + child.stderr[-4096:])
        xml = box / "code/result.xml"
        if child.returncode not in (0, 1) or xml.is_symlink() or not xml.is_file() or xml.stat().st_size > 8_000_000:
            return None
        if log:
            log.with_suffix(".xml").write_bytes(xml.read_bytes())
        result = {}
        for test in ET.parse(xml).iter("testcase"):
            key = test.get("classname", "") + "::" + test.get("name", "")
            if key in result or test.find("error") is not None:
                return None
            result[key] = ("fail" if test.find("failure") is not None else
                           "skip" if test.find("skipped") is not None else "pass")
        if bool(child.returncode) != ("fail" in result.values()):
            return None
        return result


def freeze(root, repo, quota):
    good = []
    for i, row in enumerate(candidates(root, repo)):
        tag = repo + "-" + row["fix"][:12]
        log = root / "calibration" / tag
        try:
            files = tree(root, row)
            before = run(root, row, files, log.with_suffix(".base.log"))
            if not before or "fail" not in before.values() or "pass" not in before.values():
                print(tag, "ineligible base", flush=True)
                continue
            ref = tree(root, row, True)
            after = run(root, row, ref, log.with_suffix(".ref.log"))
            if (not after or set(before) != set(after) or
                    any(after[k] != ("skip" if v == "skip" else "pass") for k, v in before.items())):
                print(tag, "ineligible reference", flush=True)
                continue
            eligible = dict(row, before=before, inputs=fingerprint(files), reference=fingerprint(ref))
            good.append(eligible)
            print(tag, "ok", len(good), flush=True)
            log.with_suffix(".json").write_text(json.dumps(eligible))
            if len(good) == quota:
                break
        except (subprocess.SubprocessError, ET.ParseError, OSError, ValueError) as exc:
            print(tag, type(exc).__name__, flush=True)
    return good


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--quota", type=int, default=8)
    cli.add_argument("--inventory", action="store_true")
    args = cli.parse_args()
    root = args.root.resolve()
    if args.inventory:
        for name in PROJECTS:
            print(name, len(list(candidates(root, name))))
    else:
        (root / "calibration").mkdir(exist_ok=True)
        with ThreadPoolExecutor(max_workers=3) as pool:
            groups = list(pool.map(lambda name: freeze(root, name, args.quota), PROJECTS))
        with (root / "freeze.json").open("x") as out:
            json.dump([r for group in groups for r in group], out, indent=2)
