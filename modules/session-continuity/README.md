# Session Continuity

[Understand](../../docs/parts/session-continuity/README.md#understand) · [Install](../../docs/parts/session-continuity/README.md#install) · [Configure](../../docs/parts/session-continuity/README.md#configure)

Use this Python 3.11+ module to move one approved task between trusted assistants on one machine. It creates a short summary from selected fields, checks current artifacts and records which assistant claimed the task. It needs no model, external service or additional package.

<a href="../../docs/parts/figures/session-continuity.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/session-continuity-mobile.webp">
    <img src="../../docs/parts/figures/session-continuity.webp" alt="One assistant saves a scoped task. The next checks the draft before resuming. Permission to publish stays with the owner." width="100%">
  </picture>
</a>

## Start with the sample

Open the extracted folder containing `modules`. On Windows, click the address bar, type `powershell` and press Enter. On Linux or macOS, open a terminal in that folder.

[PowerShell or bash]

    python -B modules/session-continuity/continuity.py --self-test
    python -B modules/session-continuity/continuity.py --demo resume
    python -B modules/session-continuity/continuity.py --demo changed

Expect `PASS`, then a sample summary and a separate hold. Only the sample uses temporary storage.

## Connect the host

1. Create a private local directory outside the project. On POSIX restrict it to its owner with mode 0700. On Windows restrict its ACL to the trusted host account. Use separate stores for separate users or trust boundaries. Keep SQLite on a local disk.
2. Import `continuity.py` from the verified installed module. Run it from the trusted host. Keep direct database access away from untrusted clients.
3. Bind the sender and recipient to authenticated identities. Check project membership, the active task, its current revision and permission for this particular transfer. Choose the destination in trusted host code. Reject an unauthorized request before reading files.
4. Supply only reviewed text and approved artifact bytes. Choose short evidence labels and resolve them independently on both sides. Never use a path from a summary. The host should limit input size and exclude secrets, personal data and unpublished text that may not leave the source.
5. Save the returned revision alongside the task in trusted host state. Feed only the returned summary into the receiving assistant as background information. Apply fresh host permission checks for every action.

### Small working example

Run this sample from the directory containing `continuity.py`. The approval flags apply only to this disposable example.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from continuity import handle

with TemporaryDirectory() as folder:
    store = Path(folder).resolve()
    task = dict(project="book", task="page-8", approved=True)
    brief = dict(goal="Check the caption.", scope="Review only.",
                 done=["Spelling checked."], pending=["Publish?"],
                 next="Check lettering.")
    saved = handle(store, "pause", harness="codex", target="hermes",
                   brief=brief, artifacts={"draft": b"Page eight"}, revision=0, **task)
    result = handle(store, "resume", harness="hermes", revision=saved["revision"],
                    artifacts={"draft": b"Page eight"}, **task)
    print(result["summary"])
```

### Automatic summaries at session boundaries

For a host with lifecycle events, call `on_session(store, request, **trusted)` after local translation. The host supplies a request with operation `session.continuity` and session state `detached` for pause or `new` for resume. This is a local callback. Do not send a new operation to the orchestration bridge. Other operations and states have no effect. The callback ignores session IDs and payloads. Pass the same trusted keyword arguments as `handle`, excluding the event. Pass the effective pack mode for this project and harness. Without host callbacks the pack supplies guidance and a self-test only.

| Event | Who can request it | Effect |
| --- | --- | --- |
| `pause` | Initial sender at revision 0 or current holder | Prepare a new handoff for one other harness. The host approves each new brief. |
| `resume` | Intended recipient at the waiting revision | Check every evidence label and digest, then claim once. |
| `inspect` | Current holder at the claimed revision | Recheck evidence and recover the summary without another claim. |
| `recall` | Sender while still waiting | Cancel the pending transfer and return the new revision to the sender. No artifact input needed. |

A pause, resume or recall increments the revision. To return a task, pause again with the current revision. Preserve the goal, scope, completed entries, pending questions and evidence labels. The host can add entries or refresh artifact bytes after review. This short record preserves questions across transfers. Track any final decisions in the host's authoritative approval record. Start a new task when the scope changes.

Use lowercase ASCII letters, digits, hyphens and underscores for IDs and labels. Begin with a letter or digit and limit each to 64 characters. Include one to twelve labeled byte strings. Brief lines must be printable single lines up to 320 characters each. Each list holds at most twelve entries. No extra brief fields are accepted.

## Boundaries and recovery

- The host must enforce its own access controls. Caller-supplied names and approval flags alone cannot establish identity. Stored summaries, IDs and SHA-256 fingerprints are sensitive. The SQLite database is local plaintext. The host controls encryption, backups and retention.
- The host must review free text. A secret pasted into a permitted text field would be stored. Raw artifacts and private session payloads are excluded. Evidence matching checks file identity. It cannot prove that a claim about a file is true.
- Treat `Hold`, database errors and missing inputs as a stop. Never rerun a task to recover a missing reply. Check the latest recorded revision first. Reuse `inspect` after a successful claim. If a draft changed while waiting, recall the handoff before submitting a replacement.
- `auto` and `on` require explicit host approval. `watch` and `off` do no storage work. Turn off the callback before detaching the pack. The installer leaves the host's private directory alone.
