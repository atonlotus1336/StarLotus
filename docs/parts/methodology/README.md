# Methodology Charter

[All parts](../README.md) · Foundation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Set a repeatable process for planning, checking work and reporting gaps.

Use this charter when someone else must be able to pick up a task. It turns a broad intention into a bounded change with an observable finish. The Constitution settles authority. This guide tells the person doing the work how to describe the plan and account for the outcome.

## Try it on a small example

**Before** — “Fix export” ends with a report that says the patch looks good. Nobody knows which file format the author checked.

**Try this** — Ask for a plan to preserve accented names in a CSV export. Give the agent one sample row and tell it that the spreadsheet app is unavailable.

**Expected result** — A useful plan names the sample, the character encoding and a round-trip comparison. Its report distinguishes a successful text comparison from the spreadsheet check that remains open.

**Watch for this** — Ask what would disprove success. If the answer is only “the command returned zero”, add a check of the exported name itself.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part methodology

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Link the charter beside your task instructions. For the first task, agree on the smallest output, one acceptance check and the reason to stop.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py methodology`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../methodology.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../docs/METHODOLOGY-CHARTER.md)

## Configure

Choose a deliverable and a check that proves it works. State who accepts the result and which failures should stop the task.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part methodology --mode watch

## What connects

- **Data flow** — Task and constraints → plan, evidence and open questions.
- **Host requirements** — An instruction file or a prompt.

## Check the result

A sample report distinguishes completed checks from untested claims.

## Remove it

Remove the charter reference.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
