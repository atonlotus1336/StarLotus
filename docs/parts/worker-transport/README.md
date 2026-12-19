# Worker Identity and Reconnect

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Reconnect to a job without confusing worktrees or recording duplicate events.

Use this when a client reconnects to a job that already exists. A worktree is a separate checkout of a project. The transport attaches its identity and incoming status events to a job record so the parent can distinguish a repeat message from new progress.

## Try it on a small example

**Before** — A disconnected worker reports the same progress twice. The dashboard counts both messages as completed work.

**Try this** — Use a sample job ledger and one known worktree. Record a progress observation, replay the identical observation and then supply a different checkout identity for comparison.

**Expected result** — The duplicate adds no second unit of work. A different checkout must be distinguished before its evidence can be attributed to the original job. The scheduler still owns job state.

**Watch for this** — A “finished” observation is insufficient to approve a patch. Check the test evidence and the actual project revision independently.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part worker-transport

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Follow the transport README with a test ledger. Run the supplied verification before connecting status events. Keep the existing scheduler and completion rules in place.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py worker-transport`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../worker-transport.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/worker-transport/README.md)

## Configure

Choose where job identities and progress records are stored. Reconnect to the same test job and verify that it cannot run twice.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part worker-transport --mode watch

## What connects

- **Data flow** — Job and worktree identity → validated status observation.
- **Host requirements** — Python 3.11+, Git, jsonschema and an existing job ledger.

## Check the result

Replay a duplicate status event. The job must receive it only once.

## Remove it

Detach the observer and keep the host ledger.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
