# Worker Identity and Reconnect

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Reconnect to the right job after a connection drops

**What it is**

Worker Identity and Reconnect is a library that associates a job with its worker and working directory. It checks those identities when a client returns after an interruption.

**How it upgrades your harness**

A reconnecting assistant can tell whether a status update belongs to the work you started and avoid counting the same event twice. This reduces the risk of relaunching an unfinished task or attaching results to the wrong checkout.

<a href="../figures/worker-transport.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/worker-transport-mobile.webp">
    <img src="../figures/worker-transport.webp" alt="The connection dropped. Start again? Look for the original job and its exact project checkout first. A lost connection alone is no reason to launch a second copy." width="100%">
  </picture>
</a>

## The connection dropped. Should I press Start again?

A failing network can hide a running job. Starting a second copy may spend the same resources twice or overwrite the first result.

Imagine two checkouts of the same project. One contains today's work and the other holds an experiment. Both have a file called `report.md`. **Worker Identity and Reconnect** helps a client find the original job in the right checkout and recognize repeated progress messages.

```text
Job 27 · checkout A · event 8   Rendering page 3
         connection lost
Job 27 · checkout A · event 8   Rendering page 3    already seen
Job 27 · checkout A · event 9   Rendering page 4    new progress
Job 27 · checkout B · event 9   Rendering page 4    wrong checkout
```

These labels illustrate the comparison. A repeated event adds no progress. A changed checkout calls for investigation. Resume the display only when the identities match. The host still needs a way to reconnect to the running worker.

## Install

The [worker component guide](../../../modules/worker-transport/COMPONENTS.md)
shows how to export transport, authorization, verification, local execution,
MCP and usage separately. Run `python -B demo.py` in the combined module
to test one approved script in a disposable checkout. The optional local
runtime is for trusted scripts only. MCP exposes read-only job reports.

For local draft checks, [Performance Runtime](../performance-runtime/README.md#understand) manages process reuse and cancellation. This transport handles identity and reconnects across jobs.

The pack supplies a standalone SQLite ledger and a one-use local callback broker. From `modules/worker-transport`, install dependencies with `python -m pip install -r requirements.txt` and run `python -B verify.py`. Existing hosts can continue to supply their own compatible ledger.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part worker-transport

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py worker-transport`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../worker-transport.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/worker-transport/README.md)

## Configure

Choose a dedicated SQLite file outside the project or use your existing host ledger. Reopen the same job and binding after a restart. A status message cannot grant execution permission.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part worker-transport --mode watch

## What connects

- **Data flow** — Job and worktree identity → validated status observation.
- **Host requirements** — Python 3.11+, Git and jsonschema. Use the included local ledger or a compatible host ledger.

## Check the result

Replay a duplicate status event. The job must receive it only once.

## Remove it

Detach the observer and keep the host ledger.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
