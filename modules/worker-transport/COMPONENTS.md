# Run a local worker and check its work

The combined pack includes six components. For a smaller download, each
component also runs from an extracted folder with its required libraries.
Use one folder per installation. Keep the license and notices beside the code.
Nothing registers a service, edits an agent profile or starts a model.

## First run

For a single export, follow START.md in its root. In the combined pack,
open `modules/worker-transport`. Use Python 3.11 or newer and Git in a
trusted environment. Activate a virtual environment first.

[PowerShell or bash]

    python -m pip install -r requirements.txt
    python -B demo.py
    python -B verify.py
    python -B check_components.py -v

The demo creates a temporary Git project, prepares a detached checkout, runs
one fixed Python script there, rejects replay, checks exact bytes and file
mode, then reads two tools over a real stdio connection. Look for
`source_unchanged`, `replay_refused` and `check_passed` set to true,
`worker_attempts` equal to 1 and `import_authorized` set to false.
The fixture disappears on exit. Digests and timings vary by run.
The transport suite skips two POSIX mode tests on Windows.

## Choose a component

| Export | Use | Required software |
| --- | --- | --- |
| transport | Prepare or reconnect a Git worktree and collect changes | Python, Git, jsonschema |
| broker | Approve or revoke a single registered call | Python |
| verifier | Compare Git evidence with a host-owned acceptance rule | Python, Git, jsonschema |
| runtime | Run one reviewed Python task in a prepared worktree | Python, Git, jsonschema |
| mcp | Expose two read-only tools over stdio | Python |
| usage | Inspect local attempts, calls, failures and elapsed time | Python |

In the combined pack, preview a separate ZIP with the command below. Change
`broker` to any export name. Append `--apply` to write a new file.
The exporter verifies source digests and refuses to overwrite files.

[PowerShell or bash]

    python -B components.py broker --output ../broker.zip

Keep the component folder on the host application's Python import path.
For a combined workflow use the combined pack. Separate exports share an
import name and should stay in separate environments. Single exports include
their own tests and shared fixture helpers. Run only the check in START.md.

## Create a job and authorize a tool

Use a host-owned folder outside the source tree. In this example `../sample`
is a trusted local project and `../state` is an existing private folder.
Keep workers away from the ledger and the approval interface.

```python
from pathlib import Path
from worker_port.local import LocalJobLedger, LocalTool
from worker_port.broker import CapabilityBroker

repo, state = Path("../sample").resolve(), Path("../state").resolve()
ledger = LocalJobLedger(state / "jobs.db", [repo, state])
job = ledger.create(session_id="review", workspace=repo,
                    route={"target": "local"}, runtime={"mode": "manual"})
tools = {"count": LocalTool("local", "length-v1", lambda args: len(args["text"]))}
host = CapabilityBroker(ledger, job["job_id"], tools, allowed=["count"])
args = {"text": "lotus"}
grant = host.approve("count", args)
print(host.call(grant, "count", args))  # 5
print(job["job_id"])
```

The allowlist defaults to empty. Call `host.revoke(grant)` before dispatch to
cancel an unused grant. Issued grants survive restart until consumed or revoked.
Version the target name whenever its behavior changes. Claims commit before
callbacks, so interruptions require manual review. Never auto-approve a request
from a worker or expose the broker object to a client.

## Prepare, run and verify

The following excerpts use the same job, repository and state folder. In a
clean Git repository with a tracked non-executable `note.txt` containing
`draft` followed by LF, prepare the worktree with the exact reviewed script.
Use LF line endings and disable automatic conversion for this example.

```python
import hashlib
from worker_port import WorkerTransport

source = b'from pathlib import Path\nPath("note.txt").write_bytes(b"ready\\n")\n'
transport = WorkerTransport(ledger, target={"target_id": "local",
    "policy_sha256": hashlib.sha256(b"example-policy").hexdigest()},
    external_source="local-example")
receipt = transport.prepare(job_id=job["job_id"], task_id="edit", goal_id=None,
    contract_sha256=hashlib.sha256(source).hexdigest(), harness="codex",
    declared_paths=["note.txt"], worktree_root=state)["receipt"]
binding = receipt["binding_id"]
print(transport.reconnect(binding)["lifecycle"])
```

Keep the binding and job ID. Reopen the same ledger with the same roots,
target and event source after restarting. Reconnection never grants execution.
Only the trusted operator should authorize the next step.

```python
from worker_port.runtime import LocalWorker

worker = LocalWorker(transport, binding, source=source, timeout=30)
approval = worker.approve()
evidence = worker.run(approval)
print(evidence["files"])
```

Use trusted, single-process scripts only. The child runs under your OS
account with isolated Python imports, minimal environment and discarded output.
**There is no filesystem or network sandbox.** A script can access files
outside the worktree. The timeout covers the direct child only. Do not run
untrusted code, spawn descendants, mix local and remote scheduling, or use a
shared mutable checkout. A failed launch consumes the attempt. Inspect the
preserved worktree and event history before preparing a new job.

Independently define the exact expected changes on the host. The verifier
checks the collected paths, digests and modes, reads the bytes again and
recollects evidence after an optional host-controlled check.

```python
from worker_port.verifier import verify_changes

expected = {"note.txt": (hashlib.sha256(b"ready\n").hexdigest(), "100644")}
result = verify_changes(transport, binding, expected,
    check=lambda root: (root / "note.txt").read_bytes() == b"ready\n")
print(result)
```

An omitted check leaves `check_passed` false. This verifier covers exact
regular-file changes. It rejects deletions and additional collected changes.
It cannot certify ignored files, code quality, or an external runtime.
Review any changes manually before import. No step merges, completes a job
or deletes a real worktree.

## Inspect an existing local job

Replace JOB_ID with the ID printed earlier. These commands open an existing
ledger read-only. The first prints JSON. The second is the launch command
for a compatible local MCP client, which supplies JSON-RPC on standard input.
Configure the component folder as its working directory, use an absolute
Python path and database path, and grant only trusted local access.

[PowerShell or bash]

    python -B -m worker_port.usage ../state/jobs.db JOB_ID
    python -B -m worker_port.mcp ../state/jobs.db JOB_ID

The server supports the [MCP 2025-06-18 lifecycle](https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle),
[stdio](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports)
and [tool discovery and calls](https://modelcontextprotocol.io/specification/2025-06-18/server/tools).
Call `worker_usage` or `worker_diagnostics` with empty arguments. The host
chooses a single job. Neither tool accepts a path, changes jobs or runs code.
Close stdin to stop. Requests are limited to 64 KiB including newline.

Usage counts local grants, dispatches and worker attempts. Elapsed milliseconds
include post-run collection. Unresolved entries can indicate a call still in
progress or a lost response. Check the host before retrying. Provider token
usage, billing and remote health are outside this report.
