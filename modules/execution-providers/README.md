# Execution Providers

[Understand](../../docs/parts/execution-providers/README.md#understand) · [Install](../../docs/parts/execution-providers/README.md#install) · [Configure](../../docs/parts/execution-providers/README.md#configure)

This Python 3.11+ module helps a trusted host decide whether to offer a job to a specific provider. It carries no private runtime, account, executable path or credential.

<a href="../../docs/parts/figures/execution-providers.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/execution-providers-mobile.webp">
    <img src="../../docs/parts/figures/execution-providers.webp" alt="If no worker started, the host can authorize a serial attempt. If the reply was lost, check the original job to avoid running it twice." width="100%">
  </picture>
</a>

## Start offline

Open the extracted folder that contains `modules`. On Windows click the address bar, enter `powershell` and press Enter. On Linux or macOS, open a terminal in that folder.

[PowerShell or bash]

    python -B modules/execution-providers/providers.py --self-test

A pass confirms the simulated fallback and hold paths. No real provider is qualified by this command.

## Inspect an existing diagnostic

Save the provider's JSON diagnostic outside your project. Replace the file and harness below. No commands inside the file are executed.

[PowerShell or bash]

    python -B modules/execution-providers/providers.py --report orca --file ../doctor.json --harness hermes

Use the same host and operating environment as the eventual job. A Windows check cannot establish WSL readiness. A saved report may be old, so this command always leaves qualification and eligibility false. Exit 0 means the selected diagnostic passed, 1 means it did not, and 2 means the input was invalid.

| Option | Diagnostic the host should supply |
| --- | --- |
| `prime` | The Prime + OMP diagnosis with a connected MCP server and visible session tools. |
| `omp` | The canonical controlled SDK feasibility report with a passing runtime lock, live SDK check and boundary assertions. |
| `orca` | The orchestration doctor report with a single matching, active harness row, full mode and production qualification. |
| `herdr` | The active runtime's pinned version and schema probe with runnable status. |

## Connect through your host

The host supplies a trusted Python driver for each installed provider. Keep this code outside untrusted projects. Run the callbacks with host-enforced deadlines. Keep the returned handles and reconciliation records in the host's durable job ledger. Use a single dispatcher per session and serialize calls to it.

1. Import `providers.py` from the installed, verified module directory. Create one pool for the current harness and runtime, including the machine, OS and profile. Recreate it when those change.
2. Implement the three methods below on a trusted driver. Call `connect` with a lowercase provider name. Leave missing tools unbound.
3. Get permission for a disposable trial and check budgets before calling `qualify`. Use empty workspaces with no production data. The host must enforce isolation and verify the actual work, including that no unauthorized writes occurred. Never derive a passing reply from the prompt alone.
4. Use the originating router's actual tier, a stable job ID and a separate authorization for each offer. Keep the host's own tool, cost, provider and approval gates active. Retain final patch application and review decisions in the parent.

```python
from providers import Providers, connect

def attach(driver, harness, runtime, mode, trial_authorized):
    pool = Providers(harness, runtime, mode=mode)
    connect(pool, "omp", driver)
    if trial_authorized:
        pool.qualify("omp", approved=True)
    return pool, pool.status("omp")

def offer_patch(pool, job_id, host_authorize):
    return pool.dispatch(job_id, "T2", "omp", authorize=host_authorize)
```

### Driver methods

- `inspect()` returns a fresh dictionary. Include exact `harness` and `runtime` strings and an `identity` that changes with provider version, executable, adapter, model, policy or account. Include booleans `installed`, `reachable`, `enabled` and `admitted` plus the native `diagnostic` object. Admission must reflect the host's own current qualification and permissions. Never place secrets in the identity. If a live check cannot run, return unreachable.
- `trial(request)` performs the named task with the specified identity and scope. Echo the fresh `challenge` field and only the evidence in the table below. The parent compares exact results. Each new attempt cancels any previous pass.
- `submit(offer)` receives `job`, `lane`, `provider`, `role`, `harness`, `runtime` and `identity`. Resolve the job from the trusted host ledger, verify that its scope matches, then reserve the launch atomically. Deduplicate across restarts. Return the same `job`, `state` set to `accepted` and a nonempty `handle`. No final verdict or patch is accepted through this method.

| Trial | Fields in addition to the challenge |
| --- | --- |
| Prime | `accepted` and `refused` filename lists partitioning the proposal, plus integer `workers_started` equal to zero. |
| OMP | `replacements` mapping the single filename to the exact revised text and boolean `applied` set to false. |
| Orca | `outputs` mapping left and right to their reversed inputs and `workers` mapping both to different worker IDs. |
| Herdr | `findings` containing one object with the supplied `file`, integer `line` 1 and `issue` equal to `over_limit`. |

A pass lasts 15 minutes by default and at most an hour. Rebinding, loss of reachability, identity change, expiry or a failed retest requires a new trial. An enabled provider still needs current admission and a positive `authorize(offer)` before dispatch. The lower-level `bind` interface is for hosts that implement equivalent native checks themselves. Modes `off` and `watch` suppress all callbacks.

## Fallback and recovery

Use Prime for T3 and T4 coordination. OMP accepts T2 through T4 coding offers under host control. Orca requires T3 or T4 and explicit `independent=True`. Herdr accepts S1 through S4 review assignments only. T0, T1 and S0 stay with the parent.

For an independent batch the host may opt into `serial=True` on an Orca offer. Only set it when the same job has an approved serial interpretation. If Orca is unavailable before handoff or returns exactly `{"state":"refused","started":false,"job":"job-id"}` with the matching ID, the pool can offer one serial attempt to an eligible OMP worker. The host must authorize that offer independently. A denied permission never triggers fallback.

A timeout, partial launch or ambiguous response returns `hold`. Stop or reconcile known workers through the host. Never create another ID to retry an uncertain job. The pool's memory covers this session only. The host ledger must prevent duplicate work after a crash or restart. Drain pending jobs before calling `unbind`.

## Optional owner controls

The trusted host can import the modules in this directory. Pass a tuple of checks to
`Providers("editor", "local", controls=(grants.allows,))`. A check receives a copy of
the offer before authorization and again just before submission. Any error or result
other than literal true blocks the job. Keep the final launch and revocation check
together in the host ledger if concurrent revocation must be atomic with launch.

Use `owner.Grants(database)` in an owner-only location outside the project. The
host must protect the database against replacement, edits and rollback. Only the
owner writes decisions. No grant expires on a timer. A host must still qualify
the provider, honor its switches and authorize every job. Losing the database
blocks access. Never restore a grant automatically.

```python
scope = dict(harness="editor", runtime="local", provider="omp",
             identity="sample", role="patch", lane="T3")
grants.decide(scope, grant=True, confirmed=True)   # explicit enrollment
grants.decide(scope, grant=False, confirmed=True)  # explicit revocation
```

## Shared restrictions and instructions

Create an owner-protected UTF-8 file containing
`{"deny":["orca"],"instructions":"Review the test output before submitting."}`.
Use `rules.SharedRules(source, mirrors)` and add `policy.allows` to the controls
alongside `grants.allows`. Removing a restriction cannot grant permission.
The host supplies a list of existing plain files in trusted directories.
Each must have these two lines in order, exactly once.

```markdown
<!-- BEGIN shared provider rules -->
<!-- END shared provider rules -->
```

Call `policy.sync()` at startup or after editing. Dispatch also refreshes the
blocks automatically. Only text between the markers changes. Use one writer.
Each file is replaced atomically with rollback attempted on error. A crash can
leave different versions across files, so rerun sync and require fresh policy
checks. Hosts that cache instructions may need a reload. Disconnected hosts
cannot receive updates until the owner source is available again.

## Sandbox enrollment and readiness

Construct `sandbox.Sandbox(scope, root, image, inspect, confirmed=True)` only
from the owner's current enrollment. Add `box.allows` to the controls. Use a
pinned lowercase SHA-256 image digest prefixed with `sha256:`. Each workspace
must be a real, direct directory underneath the enrolled root. The root itself,
an unrelated checkout or a redirected directory will block the job.

The trusted host's `inspect(job, challenge)` returns a fresh mapping with the
same job and challenge, actual scope, image and absolute workspace. It must
verify `rootless`, `isolated`, `resources_ready`, `cleanup_ready` and `enabled`.
Each must be true. Never echo requested values in place of live observations.
The adapter checks evidence only. The host must enforce isolation, lock the
checked workspace at launch, clean up and invalidate revoked enrollments.

## Reviewer cache and worker diagnostics

Use `reviewers.ReviewerCache(folder, {"review": digest})` with a private
directory and a SHA-256 pin from a trusted catalog. Install reviewed UTF-8
bytes using `cache.install("review", data)`. Include `cache.require("review")`
in the controls to stop Herdr offers if the reviewer is missing or changed.
Pass the string returned by `cache.read("review")` to the host at handoff.
Only the verified bytes are safe to use. The host owns the catalog and any
replacement pins. The kit never downloads or executes reviewer code.

The Orca diagnostic expects a READY result and a single matching ACTIVE row
with VALID production qualification. If supplied, a top-level or row-level
`workers` list must be nonempty with every status READY. Resolve worker
sign-in failures before retesting. An accepted diagnostic alone grants
neither enrollment nor launch permission.
