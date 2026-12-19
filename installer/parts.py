"""Preview or assemble explicit, offline StarLotus file packs. Never activates a host."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "docs/parts/parts.json"
NOTICES = ["LICENSE", "THIRD-PARTY-NOTICES.md", "PRIVATE-DISTRIBUTION.md"]


def read_file(root, name):
    pieces = name.split("/")
    if any(not p or p.startswith(".") or ":" in p or "\\" in p for p in pieces):
        raise ValueError(f"Unsafe pack path: {name}")
    if pieces[0] not in {"docs", "modules", "system", "practice-loop", "hooks", "n8n-integration"} and name not in NOTICES:
        raise ValueError(f"Outside pack scope: {name}")
    path = root
    for piece in pieces:
        path = path / piece
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError(f"Linked path: {name}")
    if not path.resolve(strict=True).is_relative_to(root.resolve()):
        raise ValueError(f"Outside kit: {name}")
    return path.read_bytes()


def catalog(root=ROOT):
    return json.loads(read_file(root, REGISTRY).decode("utf-8"))


def select(data, ids):
    parts = {p["id"]: p for p in data["parts"]}
    if len(parts) != len(data["parts"]):
        raise ValueError("Duplicate part ID")
    if not ids:
        raise ValueError("Choose at least one part")
    ordered, active = [], set()

    def visit(key):
        if key in ordered:
            return
        if key not in parts:
            raise ValueError(f"Unknown part: {key}")
        if key in active:
            raise ValueError(f"Circular dependency: {key}")
        part = parts[key]
        if not part["pack_files"]:
            raise ValueError(f"{key}: {part['delivery']}. Read {part['card']}")
        active.add(key)
        for requirement in part["pack_requires"]:
            visit(requirement)
        active.remove(key)
        ordered.append(key)

    for key in ids:
        visit(key)
    return [parts[key] for key in ordered]


def assemble(root, data, chosen):
    if data["common"] != NOTICES:
        raise ValueError("Missing distribution notices")
    names = sorted(set(NOTICES).union(*(p["pack_files"] for p in chosen)))
    files = {}
    for name in names:
        payload = read_file(root, name)
        if hashlib.sha256(payload).hexdigest() != data["sha256"].get(name):
            raise ValueError(f"Pack source changed: {name}")
        files[name] = payload
    intro = ["# StarLotus selected parts", "These files do not change your agent. Review LICENSE and the third-party notices first."]
    for p in chosen:
        intro.extend(["## " + p["name"] + " · " + p["delivery"], p["benefit"], p["setup"]])
        if p["delivery"] in {"Paper exercise", "Pilot example", "Index template"}:
            intro.append("This selection provides only the written example. Start at " + p["pack_files"][0] + ".")
        else:
            intro.extend(["Host requirements — " + p["host"], "Check — " + p["acceptance"], "Detach — " + p["detach"]])
        intro.append("Included files\n\n" + "\n".join("- " + f for f in p["pack_files"]))
    files["START.md"] = ("\n\n".join(intro) + "\n").encode()
    index = {"parts": [p["id"] for p in chosen],
             "sha256": {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}}
    files["selection.json"] = json.dumps(index, indent=2, sort_keys=True).encode()
    return files


def archive(files):
    # Like the full kit, store explicit entries without a platform-dependent deflater.
    buf = io.BytesIO()
    with ZipFile(buf, "w") as z:
        for name in sorted(files):
            info = ZipInfo("starlotus-parts/" + name)
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, files[name], compress_type=ZIP_STORED)
    return buf.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="*")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--profile")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = catalog()
        if args.list:
            for p in data["parts"]:
                print(p["id"], "|", p["delivery"], "|", p["name"])
            print("Profiles:", ", ".join(data["profiles"]))
            return 0
        if args.profile is not None and args.profile not in data["profiles"]:
            raise ValueError("Unknown profile")
        ids = data["profiles"].get(args.profile, []) + args.parts
        chosen = select(data, ids)
        files = assemble(ROOT, data, chosen)
        for p in chosen:
            print(p["id"], "|", p["delivery"])
        print(len(files), "files including notices and instructions")
        if not (args.apply and args.yes):
            print("PREVIEW only. No files written.")
            return 0
        if not args.output or args.output.suffix.lower() != ".zip":
            raise ValueError("Specify a new ZIP with --output")
        payload = archive(files)
        with args.output.open("xb") as handle:
            handle.write(payload)
        print("Created", args.output, "SHA256", hashlib.sha256(payload).hexdigest())
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print("BLOCKED:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
