# Recipe Miner

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Turn recurring successful work into draft skills for review.

Use the miner when you repeatedly carry out the same successful procedure. It examines a completed session transcript for sequences of three to six meaningful commands. A draft captures the steps so you can decide which assumptions should become explicit before anyone reuses them.

## Try it on a small example

**Before** — A successful export cleanup exists only in a long chat history. The next person repeats the investigation.

**Try this** — Review a sanitized practice transcript with a recurring sequence that validates a file, builds an export and checks the result. Run the miner with a separate staging directory. Inspect any draft it produces.

**Expected result** — A useful candidate identifies the repeated actions. The active skill list stays unchanged. Replace local paths, check prerequisites and try the draft on a different sample before promoting it.

**Watch for this** — A command can succeed on the wrong input. Reject any candidate that assumes a specific private path, embeds a credential or lacks a check of the intended outcome.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part recipe-miner

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Follow the miner README with a transcript you may process. Keep the staging area separate from directories that your client automatically loads.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py recipe-miner`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../recipe-miner.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/recipe-miner/README.md)

## Configure

Choose which completed tasks may supply examples. Keep drafts separate from approved skills and assign a reviewer before promoting a draft.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part recipe-miner --mode watch

## What connects

- **Data flow** — Completed local transcript → staged candidate.
- **Host requirements** — Python and a transcript you may process.
- **Optional companions** — [Master Index](../master-index/README.md)

## Check the result

A repeated sequence produces a draft without changing the active skill library.

## Remove it

Stop the miner. Keep or discard drafts separately.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
