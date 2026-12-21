"""Opt-in local task handoffs between trusted hosts. No model or network calls."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import unicodedata


class Hold(ValueError):
    """The host must resolve the cause before continuing."""


def require(value, reason):
    if not value:
        raise Hold(reason)


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", value), "invalid_id")
    return value


def line(value):
    require(type(value) is str and 0 < len(value) <= 320 and value.strip() == value
            and value.isprintable() and not any(unicodedata.category(c) == "Cf" for c in value),
            "invalid_text")
    return value


def checklist(items):
    require(type(items) is list and len(items) <= 12, "invalid_list")
    return [line(x) for x in items]


def validate(brief):
    require(type(brief) is dict and set(brief) == {"goal", "scope", "done", "pending", "next"},
            "invalid_brief")
    return dict(goal=line(brief["goal"]), scope=line(brief["scope"]),
                done=checklist(brief["done"]), pending=checklist(brief["pending"]),
                next=line(brief["next"]))


def evidence(artifacts):
    # Bytes come from the host's own approved resolver, never a path in a handoff.
    require(type(artifacts) is dict and 1 <= len(artifacts) <= 12, "missing_evidence")
    result = {}
    for key, value in artifacts.items():
        require(type(value) is bytes, "invalid_artifact")
        result[identifier(key)] = hashlib.sha256(value).hexdigest()
    return result


def summary(brief, proofs):
    fields = [("Goal", brief["goal"]), ("Scope", brief["scope"]),
              ("Completed", " / ".join(brief["done"]) or "Nothing recorded"),
              ("Evidence", ", ".join(sorted(proofs))),
              ("Awaiting a decision", " / ".join(brief["pending"]) or "None recorded"),
              ("Proposed next step", brief["next"])]
    return "\n".join(f"{label} — {value}" for label, value in fields)


def database(directory):
    root = Path(directory)
    require(root.is_absolute() and root.is_dir() and root.resolve() == root
            and not root.is_symlink(), "private_directory_required")
    if os.name == "posix":
        require(root.stat().st_uid == os.getuid() and root.stat().st_mode & 0o077 == 0,
                "private_directory_required")
    path = root / "continuity-v1.sqlite"
    require(not path.is_symlink() and (not path.exists() or
            (path.is_file() and path.stat().st_nlink == 1)), "invalid_store")
    return sqlite3.connect(path, timeout=3)


def handle(directory, event, *, project, task, harness, revision, artifacts=None,
           approved=False, target=None, brief=None, mode="auto"):
    """The host authenticates both endpoints and approves exactly the data supplied."""
    require(mode in ("auto", "on", "off", "watch"), "invalid_mode")
    if mode in ("off", "watch"):
        return {"state": mode}
    require(approved is True, "approval_required")
    require(event in ("pause", "resume", "inspect", "recall"), "invalid_event")
    key = (identifier(project), identifier(task))
    identifier(harness)
    require(type(revision) is int and 0 <= revision < 2**63 - 1, "invalid_revision")
    proofs = None if event == "recall" else evidence(artifacts)
    if event == "pause":
        require(identifier(target) != harness, "same_harness")
        brief = validate(brief)
    else:
        require(target is None and brief is None, "unexpected_input")

    with closing(database(directory)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS transfers (
            project TEXT, task TEXT, revision INTEGER, sender TEXT, recipient TEXT,
            phase TEXT, brief TEXT, evidence TEXT, PRIMARY KEY(project,task))""")
        row = db.execute("SELECT revision,sender,recipient,phase,brief,evidence FROM transfers "
                         "WHERE project=? AND task=?", key).fetchone()
        if row is None:
            require(event == "pause" and revision == 0, "unknown_task")
        else:
            current, sender, recipient, phase, saved, hashes = row
            require(harness == (sender if event == "recall" else recipient), "wrong_recipient")
            require(current == revision, "stale_revision")
            require(phase in ("waiting", "claimed"), "invalid_state")
            if event == "recall":
                require(phase == "waiting", "already_claimed")
                db.execute("UPDATE transfers SET recipient=sender, phase='claimed', "
                           "revision=revision+1 WHERE project=? AND task=?", key)
                return dict(state="recalled", revision=revision + 1, grants=[])
            prior = validate(json.loads(saved))
            if event == "pause":
                require(phase == "claimed", "resume_first")
                require(all(brief[k] == prior[k] for k in ("goal", "scope")), "changed_scope")
                for field in ("pending", "done"):
                    require(set(prior[field]).issubset(brief[field]), "lost_history")
                require(set(json.loads(hashes)).issubset(proofs), "lost_evidence")
            else:
                require(json.loads(hashes) == proofs, "evidence_changed")
                brief = prior
        if event == "pause":
            sender, recipient, phase = harness, target, "waiting"
            db.execute("INSERT OR REPLACE INTO transfers VALUES (?,?,?,?,?,?,?,?)",
                       (*key, revision + 1, sender, recipient, phase, json.dumps(brief),
                        json.dumps(proofs, sort_keys=True)))
            revision += 1
        elif event == "resume":
            require(phase == "waiting", "already_claimed")
            phase = "claimed"
            db.execute("UPDATE transfers SET phase=?,revision=revision+1 WHERE project=? AND task=?",
                       (phase, *key))
            revision += 1
        else:
            require(phase == "claimed", "resume_first")
        return dict(project=project, task=task, revision=revision, state=phase,
                    sender=sender, recipient=recipient, brief=brief, evidence=proofs,
                    summary=summary(brief, proofs), grants=[])


def on_session(directory, request, **trusted):
    """Route a translated lifecycle notification. Never import its text or permissions."""
    if request.operation != "session.continuity":
        return None
    event = {"detached": "pause", "new": "resume"}.get(request.session_state)
    if event is None:
        return None
    return handle(directory, event, **trusted)


def example(directory, changed=False):
    data = dict(project="book", task="caption-8", artifacts={"draft": b"Page eight"},
                approved=True)
    brief = dict(goal="Check the caption on page eight.", scope="Review the draft only.",
                 done=["Checked the spelling."], pending=["May this page be published?"],
                 next="Compare the caption with the illustration.")
    saved = handle(directory, "pause", harness="codex", target="hermes",
                   revision=0, brief=brief, **data)
    if changed:
        data["artifacts"] = {"draft": b"New draft"}
    try:
        result = handle(directory, "resume", harness="hermes", revision=saved["revision"], **data)
    except Hold as exc:
        if changed and str(exc) == "evidence_changed":
            return {"state": "hold", "reason": str(exc)}
        raise
    if changed or result["brief"] != brief or result["grants"] or result["state"] != "claimed":
        raise RuntimeError("Handoff check failed")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test", action="store_true")
    action.add_argument("--demo", choices=("resume", "changed"))
    args = parser.parse_args()
    cases = [False, True] if args.self_test else [args.demo == "changed"]
    for changed in cases:
        with tempfile.TemporaryDirectory() as directory:
            result = example(Path(directory).resolve(), changed)
        if args.demo:
            print(json.dumps(result, indent=2))
    if args.self_test:
        print("PASS")


if __name__ == "__main__":
    main()
