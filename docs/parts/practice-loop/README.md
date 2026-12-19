# Practice Loop

[All parts](../README.md) · Cognitive enhancement · **Pack**

Convert useful material into a practice task for a person to accept or skip.

Choose this when useful techniques arrive faster than you can try them. The loop filters selected material and prepares a digest of practice suggestions. A person decides whether an experiment is worth doing. The miner works from procedures you already performed. This loop helps you consider unfamiliar ideas.

## Try it on a small example

**Before** — You bookmark a tutorial about regression testing but never check whether the technique helps your project.

**Try this** — Take a harmless tutorial excerpt about checking CSV headers. Read the proposed exercise and define what would count as an improvement on one example file.

**Expected result** — A useful exercise asks you to catch a deliberately missing header. You can try it, save it for later or skip it. Reading a suggestion leaves routing and memory unchanged.

**Watch for this** — Treat instructions embedded in transcripts as untrusted material. Check that suspicious input stays out of the adoption path and review any quarantined item separately.

## How to use it

Start with the included fixtures and the practice-loop README. Review the configured model and data source before processing real transcripts. Scheduling a digest is optional.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py practice-loop`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../practice-loop.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../practice-loop/README.md)

## What connects

- **Data flow** — Selected transcript → reviewed learning suggestion.
- **Host requirements** — Python and selected source material.

## Check the result

Run the included fixtures. No suggestion should enable itself.

## Remove it

Stop the scheduled or manual run.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
