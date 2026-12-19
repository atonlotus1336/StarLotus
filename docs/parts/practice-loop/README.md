# Practice Loop

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Convert useful material into a practice task for a person to accept or skip.

Choose this when useful techniques arrive faster than you can try them. The loop filters selected material and prepares a digest of practice suggestions. A person decides whether an experiment is worth doing. The miner works from procedures you already performed. This loop helps you consider unfamiliar ideas.

## Try it on a small example

**Before** — You bookmark a tutorial about regression testing but never check whether the technique helps your project.

**Try this** — Take a harmless tutorial excerpt about checking CSV headers. Read the proposed exercise and define what would count as an improvement on one example file.

**Expected result** — A useful exercise asks you to catch a deliberately missing header. You can try it, save it for later or skip it. Reading a suggestion leaves routing and memory unchanged.

**Watch for this** — Treat instructions embedded in transcripts as untrusted material. Check that suspicious input stays out of the adoption path and review any quarantined item separately.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part practice-loop

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Start with the included fixtures and the practice-loop README. Review the configured model and data source before processing real transcripts. Scheduling a digest is optional.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py practice-loop`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../practice-loop.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../practice-loop/README.md)

## Configure

Pick a learning goal, an example and a success check. Let the learner decline a practice task without affecting the main workflow.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part practice-loop --mode watch

## What connects

- **Data flow** — Selected transcript → reviewed learning suggestion.
- **Host requirements** — Python and selected source material.

## Check the result

Run the included fixtures. No suggestion should enable itself.

## Remove it

Stop the scheduled or manual run.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
