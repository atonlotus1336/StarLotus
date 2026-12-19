# Goals and Goalposts

[All parts](../README.md) · Safety and governance · **Included in core**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Give long jobs a finite endpoint, evidence checks and a stopping rule.

Use a goalpost for work that can take several attempts. Record a stable goal identifier, a finite endpoint, the checks that establish success and the resource limits. At each checkpoint, compare the actual evidence with that original agreement. Keep the same identity and limits through handoffs.

## What travels with a handoff?

| Record | Example |
|---|---|
| Fixed endpoint | All 12 rows open in the target spreadsheet. |
| Evidence so far | Row count passes. The opening test still fails. |
| Remaining limit | One of the two agreed attempts remains. |
| Next decision | Recheck encoding on a copy. If it still fails, stop and report the blocker. |

Keep these records under the same goal identifier. A checkpoint can preserve useful work without marking the goal complete.

## Try it on a small example

**Before** — Each retry fixes one symptom. A new session forgets why the previous attempt failed and starts counting its budget from zero.

**Try this** — Define a successful export as preserving all rows and opening in the target spreadsheet. Give the next session a passing row count, a failed opening check and the remaining attempts.

**Expected result** — The goal stays open. The next action addresses the failed opening check. At the agreed limit the worker reports the unresolved condition and preserves the evidence for a handoff.

**Watch for this** — Try replacing the opening check with “file exists”. That would weaken the endpoint. Record any approved change to the goal explicitly so a retry cannot silently redefine success.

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
