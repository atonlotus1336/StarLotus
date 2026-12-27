# Goals and Goalposts

[All parts](../README.md) · Safety and governance · **Included in core**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Know when a long task is really finished

**What it is**

Goals and Goalposts is the core's way to turn an open-ended request into a finite outcome, intermediate checks and stopping conditions. Each check compares observed results with the agreed goal.

**How it upgrades your harness**

You can distinguish activity from usable progress, catch regressions and resume an interrupted job with its original success criteria. This is especially helpful when multiple agents hand work to one another.

<a href="../figures/goalposts.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/goalposts-mobile.webp">
    <img src="../figures/goalposts.webp" alt="Is the export really usable? The original goal was to open twelve records in a spreadsheet. The goal stays open. Fix the file within the agreed limits or report the blocker." width="100%">
  </picture>
</a>

## A file with twelve rows can still be a failed export

Your goal was to open twelve customer records in a spreadsheet. The agent counts twelve lines in the output file and declares success. The spreadsheet refuses to open it.

A **goalpost** is a point where the agent checks the evidence against the result you originally asked for. It keeps an unfinished task from quietly becoming an easier one.

## What travels with a handoff?

| Record | Example |
|---|---|
| Fixed endpoint | All 12 rows open in the target spreadsheet. |
| Evidence so far | Row count passes. The opening test still fails. |
| Remaining limit | One of the two agreed attempts remains. |
| Next decision | Recheck encoding on a copy. If it still fails, stop and report the blocker. |

Keep these records under the same goal identifier. A checkpoint can preserve useful work without marking the goal complete.

If the second attempt still produces an unreadable file, the useful outcome is a clear report of the failed check and the saved work. Starting a new chat should never reset the agreed attempt limit.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the shared core through a host that stores progress. Agree on the endpoint, evidence and stopping limits before starting a long task. Test recovery with a sample handoff first.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../docs/v2/GOALS-AND-ROUTING.md)

## Configure

Define the finish condition, evidence, remaining budget and stop rule. Check that meeting a test count alone cannot close an unusable deliverable.

## What connects

- **Data flow** — Goal, limits and evidence → continue, hold or complete.
- **Host requirements** — A host that retains task identity and progress.
- **Required for full use** — [Orchestration Core](../orchestration-core/README.md)

## Check the result

An unfinished acceptance test keeps the goal open. Retries retain the same limits.

## Remove it

Restore the prior goal handler and preserve existing records.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
