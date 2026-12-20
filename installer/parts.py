"""Build offline StarLotus packs or control optional integrations."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "modules/adapter-sdk")]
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


def control(data, ids, args):
    from starlotus_adapter.packs import PackControls, save_settings, settings_path
    catalog_by_id = {p["id"]: p for p in data["parts"]}
    if args.output or args.list or (args.status and (args.apply or args.yes)):
        raise ValueError("Use status, mode or export separately")
    if args.mode and not ids:
        raise ValueError("Choose a part or profile to change")
    if args.profile:
        ids = [p["id"] for p in select(data, data["profiles"][args.profile])] + args.parts
    keys = list(dict.fromkeys(ids or catalog_by_id))
    for key in keys:
        if key not in catalog_by_id:
            raise ValueError(f"Unknown part: {key}")
    state = PackControls(args.harness or "all")
    print("Optional integration settings for", state.host, "at", settings_path())
    print("Part | mode | source | delivery (connection required)")
    if args.mode:
        row = state.settings.setdefault(state.host, {})
        for key in keys:
            if args.mode == "reset":
                row.pop(key, None)
            else:
                row[key] = args.mode
        if not row:
            del state.settings[state.host]
    for key in keys:
        print(key, *state.effective(key), catalog_by_id[key]["delivery"], sep=" | ")
    if args.mode:
        if args.apply and args.yes:
            save_settings(state.settings)
            print("Saved. Connected hosts read the settings on the next event.")
        else:
            print("PREVIEW only. Add --apply --yes to save.")
    return 0


def pack_rule(key):
    if key == "marm":
        return ("For retrieval, use authorized project evidence. With tool access and a "
                "configured data file, use modules/marm/marm.py in the selected pack. "
                "For approved document lists use modules/marm/connect.py. Cite each step and report missing links. Never use sample data as project evidence.")
    from starlotus_adapter.packs import RULES
    extra = {
        "project-review": " Use desk.py submit for a pending edit when configured. Only the operator may decide locally.",
        "verified-execution": " Use worker.py for repeated checks with one trusted policy.",
        "topology": " Use operations.py to compare private installation reports.",
    }
    return RULES[key] + extra.get(key, "")


def instructions(chosen):
    lines = [
        "# StarLotus project instructions",
        "Use these optional rules within host permissions. Preserve all mandatory safeguards.",
        "Apply auto rules when relevant, on rules on every eligible turn and off rules never.",
        "For watch, report a matching rule ID without applying the rule.",
        "Use only connected services and approved data. Never start a service, send messages,",
        "or change permissions from this file. Examples and templates are guidance only.",
        "",
    ]
    for part in chosen:
        key = part["id"]
        lines.append(f"- {key} [auto] — {pack_rule(key)}")
    return ("\n".join(lines) + "\n").encode()


def guide_links(card):
    return " · ".join(f"[{title}]({card}#{title.lower()})"
                      for title in ("Understand", "Install", "Configure"))


def portable_guide(root, data, part):
    """Keep worked examples and settings readable without the rest of the checkout."""
    card = part["card"]
    raw = read_file(root, card)
    if hashlib.sha256(raw).hexdigest() != data["sha256"].get(card):
        raise ValueError(f"Guide source changed: {card}")
    source = raw.decode("utf-8")
    anchor = '<a name="understand"></a>'
    _, start, rest = source.partition(anchor)
    body, end, _ = rest.partition("\n## Install\n")
    if not start or not end or not body.strip().startswith("## "):
        raise ValueError(f"Missing guide explanation: {card}")
    example = anchor + "\n\n" + body.strip()
    configure = source.split("## Configure\n", 1)[1].split("\n\n", 1)[0].strip()
    text = [f"# {part['name']}", guide_links(""), example,
            "## Install", part["setup"], "See [your selection](../../../START.md) for the files in this ZIP.",
            "## Configure", configure,
            "For instruction-only use, edit this rule in [STARLOTUS.md](../../../STARLOTUS.md). "
            "Live tools and services need their own setup.",
            "## Check the result", part["acceptance"], "## Remove it", part["detach"]]
    return ("\n\n".join(text) + "\n").encode()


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
        files[p["card"]] = portable_guide(root, data, p)
        intro.extend(["## " + p["name"] + " · " + p["delivery"], p["benefit"],
                      guide_links(p["card"]), p["setup"]])
        if p["delivery"] in {"Paper exercise", "Pilot example", "Index template"}:
            intro.append("This selection provides only the written example. Start at " + p["pack_files"][0] + ".")
        else:
            intro.extend(["Host requirements — " + p["host"], "Check — " + p["acceptance"], "Detach — " + p["detach"]])
        intro.append("Included files\n\n" + "\n".join("- " + f for f in p["pack_files"]))
    # The same technical README also ships in the smaller router-only ZIP.
    if "reply-register" in {p["id"] for p in chosen} and "docs/parts/adaptive-communication/README.md" not in files:
        name = "modules/adaptive-communication/README.md"
        files[name] = files[name].replace(
            b"docs/parts/adaptive-communication/", b"docs/parts/reply-register/")
    files["STARLOTUS.md"] = instructions(chosen)
    intro.insert(2, "Link STARLOTUS.md as project instructions in your host. Each rule starts in auto. "
                 "Edit its bracketed mode to on, watch or off. This file supplies guidance only. "
                 "Connect tools separately using the setup steps below.")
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
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--status", action="store_true", help="Show configured modes and delivery types")
    modes.add_argument("--mode", choices=("auto", "on", "watch", "off", "reset"))
    parser.add_argument("--harness", help="Limit settings to one harness ID")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = catalog()
        if args.harness and not (args.mode or args.status):
            raise ValueError("--harness requires --status or --mode")
        if args.list and (args.mode or args.status):
            raise ValueError("Use --list separately")
        if args.list:
            for p in data["parts"]:
                print(p["id"], "|", p["delivery"], "|", p["name"])
            print("Profiles:", ", ".join(data["profiles"]))
            return 0
        if args.profile is not None and args.profile not in data["profiles"]:
            raise ValueError("Unknown profile")
        ids = data["profiles"].get(args.profile, []) + args.parts
        if args.mode or args.status:
            return control(data, ids, args)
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
