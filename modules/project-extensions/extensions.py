"""Project-bound entry point for the three built-in checks."""
import argparse
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path, PureWindowsPath
import stat

KEY = "project-extensions"
HERE = Path(__file__).resolve().parent
LEVELS = ("off", "watch", "auto", "on")
MIB = 1024 * 1024


def require(condition):
    if not condition:
        raise ValueError("invalid selection")


def checked(path):
    for node in (*reversed(path.parents), path):
        info = node.lstat()
        require(not stat.S_ISLNK(info.st_mode)
                and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return path


def content(path, limit):
    info = checked(path).stat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= limit)
    with path.open("rb") as stream:
        require(os.path.samestat(info, os.fstat(stream.fileno())))
        raw = stream.read(limit + 1)
        require(len(raw) <= limit)
        return raw


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def active_mode(project):
    key = digest(os.fsencode(os.path.normcase(str(project))))
    store = Path.home() / ".starlotus" / "projects" / key
    require(not os.path.lexists(store / "install.lock"))
    state = json.loads(content(store / "project.json", 16 * MIB))["current"]
    require(KEY in state["roots"] and state["targets"] and state["hosts"])
    files = state["files"]
    require(state["pack_id"] == digest((json.dumps(files, sort_keys=True, indent=2) + "\n").encode()))
    for name in ("extensions.py", "checks.py"):
        require(files[f"modules/{KEY}/{name}"] == digest(content(HERE / name, MIB)))
    modes = [target["modes"][KEY] for target in state["targets"].values()]
    prefs = Path(os.environ.get("STARLOTUS_PACK_SETTINGS", Path.home() / ".starlotus" / "packs.json"))
    require(prefs.is_absolute())
    try:
        settings = json.loads(content(prefs, MIB))
    except FileNotFoundError:
        pass
    else:
        require(set(settings) == {"version", "modes"} and settings["version"] == 1)
        saved = settings["modes"]
        for host in state["hosts"]:
            modes.append(saved.get(host, {}).get(KEY, saved.get("all", {}).get(KEY, "on")))
    return min(modes, key=LEVELS.index)


def selected(project, value):
    parts = value.replace("\\", "/").split("/")
    require(not PureWindowsPath(value).drive and ":" not in value)
    require(all(p and not p.startswith(".") and not p.endswith((" ", "."))
                and not (os.path.isreserved(p) if hasattr(os.path, "isreserved")
                         else PureWindowsPath(p).is_reserved()) for p in parts))
    path = checked(project.joinpath(*parts))
    require(path.resolve(strict=True).is_relative_to(project))
    return path


def names(folder):
    result = []
    with os.scandir(folder) as entries:
        for n, entry in enumerate(entries):
            require(n < 10000)
            info = os.lstat(entry.path)  # DirEntry.stat may omit the link count on Windows.
            require(not stat.S_ISLNK(info.st_mode)
                    and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
            if stat.S_ISREG(info.st_mode):
                require(info.st_nlink == 1)
                result.append(entry.name)
    return result


def sources(project, paths, suffix):
    require(1 <= len(paths) <= 32)
    data, seen = [], set()
    budget = 8 * MIB
    for value in paths:
        path = selected(project, value)
        require(path.suffix.lower() == suffix and path.resolve() not in seen)
        seen.add(path.resolve())
        raw = content(path, min(budget, 2 * MIB))
        budget -= len(raw)
        data.append(raw.decode("utf-8-sig"))
    return data


def builtins_only():
    spec = spec_from_file_location("extension_checks", checked(HERE / "checks.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def demo(checks):
    return {"pages": checks.pages(["page-01.png", "page-03.png"]),
            "renpy": checks.renpy(["label start:\n    jump ending"]),
            "json": checks.json_files(['{"size": 1, "size": 2}'])}


def dispatch(args):
    if args.demo or args.self_test:
        require(args.project is None)
        checks = builtins_only()
        examples = demo(checks)
        if args.demo:
            return examples, 0
        require([r["issues"][0]["code"] for r in examples.values()] ==
                ["missing_pages", "target_not_in_selection", "duplicate_key"])
        require(checks.pages(["1.png"])["status"] == checks.renpy(["label start:"])["status"]
                == checks.json_files(["{}"])["status"] == "clear")
        return {"self_test": "PASS"}, 0
    require(args.project)
    project = checked(Path(args.project).expanduser().absolute()).resolve(strict=True)
    require(project.is_dir())
    mode = active_mode(project)
    if mode in ("off", "watch"):
        return {"status": mode, "checked": 0}, 2
    checks = builtins_only()
    if args.pages is not None:
        result = checks.pages(names(selected(project, args.pages)))
    elif args.renpy:
        result = checks.renpy(sources(project, args.renpy, ".rpy"))
    else:
        result = checks.json_files(sources(project, args.json, ".json"))
    return result, int(result["status"] != "clear")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project", help="Project root selected during integration")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true")
    group.add_argument("--self-test", action="store_true")
    group.add_argument("--pages", metavar="FOLDER")
    group.add_argument("--renpy", nargs="+", metavar="FILE")
    group.add_argument("--json", nargs="+", metavar="FILE")
    try:
        output, code = dispatch(parser.parse_args())
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RuntimeError, ImportError):
        output, code = {"status": "blocked", "hint": "Check installation, version and selected paths."}, 2
    print(json.dumps(output, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
