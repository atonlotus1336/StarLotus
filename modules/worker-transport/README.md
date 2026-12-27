# Portable worker transport and local execution

**Worker Identity and Reconnect** · [Understand](../../docs/parts/worker-transport/README.md#understand) · [Install](../../docs/parts/worker-transport/README.md#install) · [Configure](../../docs/parts/worker-transport/README.md#configure)

<a href="../../docs/parts/figures/worker-transport.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/worker-transport-mobile.webp">
    <img src="../../docs/parts/figures/worker-transport.webp" alt="The connection dropped. Start again? Look for the original job and its exact project checkout first. A lost connection alone is no reason to launch a second copy." width="100%">
  </picture>
</a>

Use this pack to reconnect to a Git worktree, collect proposed changes and
recognize duplicate progress messages. The host controls scheduling, execution,
approval and completion. No network, account, model or host profile is needed
for the local checks.

For the six-component walkthrough, read [Run a local worker](COMPONENTS.md).
After installing the requirements below, run `python -B demo.py` for a temporary
Git example and `python -B check_components.py` for the additional checks.
The optional runtime executes a trusted, host-approved Python script under the
current account. It provides no OS sandbox. Importing transport starts nothing.

## Install this part

Use Python 3.11 or later and Git. Open a terminal in the extracted
`modules/worker-transport` folder. With your chosen virtual environment active,
run the following commands. Dependency installation may need network access
unless a local wheel cache is available.

[PowerShell or bash]

    python -m pip install -r requirements.txt
    python -B verify.py

The verifier uses temporary Git repositories. Windows skips two POSIX file
mode checks. The test suite needs no separate checkout or service.

## Run a local example

Run this Python example in the same folder, with a clean, trusted Git project
at `../sample` and an existing private folder at `../state` outside that project.
Use an empty state folder for the first run. The example stores job metadata
in SQLite and creates a detached worktree. Keep the job ID and binding ID to
reconnect. Use Git worktree management to remove a worktree only after
reviewing any uncollected work.

```python
from pathlib import Path
from worker_port import WorkerTransport
from worker_port.local import LocalJobLedger

repo = Path("../sample").resolve(strict=True)
state = Path("../state").resolve(strict=True)
ledger = LocalJobLedger(state / "jobs.db", [repo, state])
job = ledger.create(session_id="sample", workspace=repo,
                    route={"target": "local"}, runtime={"mode": "manual"})
# These example digests identify the sample policy and task only.
worker = WorkerTransport(ledger, target={"target_id": "local", "policy_sha256": "a"*64},
                         external_source="local-demo")
result = worker.prepare(job_id=job["job_id"], task_id="edit", goal_id=None,
                        contract_sha256="b"*64, harness="codex",
                        declared_paths=["note.txt"], worktree_root=state)
binding = result["receipt"]["binding_id"]
print(job["job_id"], binding, result["receipt"]["worktree"])
print(worker.reconnect(binding)["launch_permitted"])  # False
```

For a restart, open the same ledger with the same roots and reconstruct
`WorkerTransport` with the same target and event source. Call
`worker.reconnect(binding)` using the saved binding ID. Do not create a
replacement job. Read `ledger.events(job_id)` for its local event history.
The local ledger holds job identity and observations. It leaves the job in
`created` and cannot approve, launch, complete or merge work. A host needing
those transitions must own its ledger from the outset.

## Optional local tool callback

A trusted caller can register a synchronous Python callback. Only the host
may grant access. Keep the database and its folder writable only by trusted
host code. Do not give a worker the ledger, grant interface or database path.

```python
from worker_port.local import LocalBroker, LocalTool

broker = LocalBroker(ledger, {"length": LocalTool("local", "length-v1",
                                                  lambda args: len(args["text"]))})
args = {"text": "lotus"}
request = broker.grant(job["job_id"], "length", args)
print(broker.dispatch(request, job["job_id"], "length", args))  # 5
```

A grant binds job, session, alias, server, tool name and arguments. Use a
new tool name when behavior changes. A claim commits before dispatch. A
callback failure or lost reply consumes the grant. Investigate the event
history before any new grant. This is a local callback interface, without
a remote authentication service or an execution sandbox.

## Connect an existing host

If the host already manages jobs, pass its compatible ledger directly.
Avoid creating a second database for an existing job. Supply trusted host
values and use the original integration interface.

```python
from worker_port import WorkerTransport

worker = WorkerTransport(
    existing_ledger,
    target={"target_id": approved_target_id, "policy_sha256": approved_policy_sha256},
    external_source=approved_status_source,
)
```

Only trusted host configuration supplies those values. The policy fingerprint
must cover the target, external source, transport and allowed roots. A change to
any binding requires a new fingerprint and host reconciliation. An event cannot
enroll its own target, choose the ledger, or authorize a command.

The ledger port supplies `path`, `allowed_roots`, `get`, `_connect`, `_event` and
`_name` with the existing owner semantics. The same database receives two worker
extension tables; canonical jobs and their transitions stay with the owner.

Call `prepare`, `reconnect`, `reconcile`, `collect`, or `preserve` through the host.
Call `bind_external` from the host before accepting `observe_external` events.
The closed event schema rejects commands, prompts, approvals and review verdicts.
External `done` is an observation, not evidence of verified completion.

## Transport boundary

There is no default host, username, key, repository, shell, or SSH command here.
Use the existing topology and authenticated transport owner to deliver bounded
JSON to a fixed host endpoint. Keep strict host-key and capability checks there.
This module does not install that endpoint or qualify an SSH/CLI integration.
Do not expose these Python methods as an unauthenticated network API.

## Test it worked

From this directory, run:

```bash
python verify.py
```

The self-test uses the local ledger and real temporary Git worktrees. It
checks changed bytes, preservation, duplicate events, forged bindings, changed
targets, dirty source and escaping paths. Fixtures do not prove live SSH or
upstream CLI behavior. Qualify each real harness and transport separately before
activation. Tests do not change an installed host's policy or invoke models.

`PROVENANCE.json` identifies the curated source sections and generated text.
File fingerprints normalize a UTF-8 BOM, line endings and final blank lines so
the sanitizer's text encoding does not invalidate unchanged code. All remaining
content is hashed. Regenerate from the canonical source when those sections change; do not
silently fork their security behavior. Generation excludes host-specific SSH
helpers and substitutes recipient-owned target and event-source bindings.

The separate `portable_sha256` entries cover the exact distributed bytes of the local adapter, requirements and verifier.
