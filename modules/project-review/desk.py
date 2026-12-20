"""Persistent proposal queue with local human review. No network listener."""
import argparse
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review
from contract import checked, digest, fixture, load, read, require

STATE = Path.home() / ".starlotus" / "reviews"


def directory(root):
    return STATE / "queue" / digest(str(root.resolve(strict=True)).encode())


def submit(root, request, policy):
    change = load(request)
    report = checked(root, change, load(policy))[-1]
    key = report["id"]
    folder = directory(root)
    folder.mkdir(parents=True, mode=0o700, exist_ok=True)
    dest = folder / (key + ".json")
    require(not dest.exists(), "Already submitted")
    review.save(dest, read(request))
    if load(dest) != change:
        raise ValueError("Draft changed during submission")
    return key


def status(root, key):
    require(re.fullmatch("[0-9a-f]{64}", key), "Invalid ID")
    item = STATE / key
    if (item / "undone").exists():
        return "restored"
    if (item / "applied").exists():
        return "applied"
    if item.exists():
        return "inspect backup"
    if (directory(root) / (key + ".dismissed")).exists():
        return "dismissed"
    return "pending"


def listing(root):
    result = []
    for path in sorted(directory(root).glob("*.json")):
        state = status(root, path.stem)
        change = load(path)
        result.append(dict(id=path.stem, status=state, file=change["file"],
                           before=change["before"], after=change["after"]))
    return result


def decide(root, key, policy, action, ask):
    current = status(root, key)
    request = directory(root) / (key + ".json")
    require(request.is_file(), "No matching proposal")
    if action == "undo":
        require(current == "applied", "Nothing to undo")
        return review.undo(root, key, STATE, confirm=ask)
    require(current == "pending", "No pending proposal")
    if action == "dismiss":
        if not ask("dismiss", {"id": key, "file": load(request)["file"]}):
            return "Cancelled"
        review.save(request.with_suffix(".dismissed"), b"dismissed")
        return "Dismissed"
    require(action == "apply", "Unsupported decision")

    def confirm(action, report):
        require(report["id"] == key, "The policy or proposal changed")
        return ask(action, report) and status(root, key) == "pending"

    return review.apply(root, request, policy, STATE, confirm=confirm)


def window(root, policy):
    import tkinter as tk
    from tkinter import messagebox, ttk
    app = tk.Tk()
    app.title("StarLotus  /  Project Review")
    app.geometry("840x600")
    app.minsize(540, 420)
    ttk.Label(app, text=str(root.resolve()), padding=12).pack(anchor="w")
    table = ttk.Treeview(app, columns=("state", "file", "id"), show="headings", height=6)
    for field, title in zip(table["columns"], ["Decision", "File", "Proposal"]):
        table.heading(field, text=title)
    table.pack(fill="x", padx=12)
    details = tk.Text(app, height=12, wrap="word", padx=12, pady=12)
    details.pack(fill="both", expand=True, padx=12, pady=8)
    bar = ttk.Frame(app, padding=12)
    bar.pack(fill="x")
    proposals = {}

    def refresh():
        table.delete(*table.get_children())
        proposals.clear()
        for item in listing(root):
            key = item["id"]
            proposals[key] = item
            table.insert("", "end", iid=key, values=(item["status"], item["file"], key[:12]))
        preview()

    def preview(event=None):
        selected = table.selection()
        details.configure(state="normal")
        details.delete("1.0", "end")
        details.insert("1.0", json.dumps(proposals[selected[0]], indent=2) if selected
                       else "Select an edit to compare the original and proposed text.")
        details.configure(state="disabled")

    def ask(action, report):
        return messagebox.askyesno("Confirm " + action, action.upper() + "\n" +
                                   json.dumps(report, indent=2), default="no", parent=app)

    def handle(action):
        try:
            if action != "refresh":
                require(table.selection(), "Select a proposal")
                result = decide(root, table.selection()[0], policy, action, ask)
                messagebox.showinfo("Project Review", result)
            refresh()
        except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            messagebox.showerror("Decision blocked", str(exc))

    table.bind("<<TreeviewSelect>>", preview)
    for op in ("refresh", "dismiss", "undo", "apply"):
        ttk.Button(bar, text=op.title(), command=lambda a=op: handle(a)).pack(side="left", padx=4)
    refresh()
    app.mainloop()


def self_test():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    with TemporaryDirectory() as tmp, patch.object(sys.modules[__name__], "STATE", Path(tmp)/"state"):
        root = Path(tmp) / "project"
        root.mkdir()
        change, rules = fixture(root)
        request, policy = root / "change.json", root.parent / "policy.json"
        request.write_text(json.dumps(change))
        policy.write_text(json.dumps(rules))
        key = submit(root, request, policy)
        assert decide(root, key, policy, "apply", lambda *_: False) == "Cancelled"
        assert listing(root)[0]["status"] == "pending"
        decide(root, key, policy, "dismiss", lambda *_: True)
        assert status(root, key) == "dismissed"
        print("PASS")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--self-test", action="store_true")
    cli.add_argument("action", nargs="?", choices=["submit", "list", "open"])
    cli.add_argument("root", nargs="?", type=Path)
    cli.add_argument("--request", type=Path)
    cli.add_argument("--policy", type=Path)
    args = cli.parse_args()
    if args.self_test:
        self_test()
    elif not args.root or not args.action:
        cli.error("Supply action and project")
    elif args.action == "list":
        print(json.dumps(listing(args.root)))
    elif not args.policy or args.policy.resolve().is_relative_to(args.root.resolve()):
        cli.error("Supply trusted --policy outside this project")
    elif args.action == "submit":
        if not args.request:
            cli.error("Supply --request")
        print(submit(args.root, args.request, args.policy))
    else:
        window(args.root, args.policy)
