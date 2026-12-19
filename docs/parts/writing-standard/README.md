# Writing Standard

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Apply consistent technical writing rules and optionally check them with a linter.

Use the writing standard when inconsistent wording could cause someone to do the wrong thing. Strict applies to procedures and errors. It favors active voice, one action per step, consistent terms and instructions of at most 20 words. Flavored gives reports more vocabulary freedom with a 25-word sentence limit. Both draw on Simplified Technical English (STE).

## Try it on a small example

**Before** — “The relevant file should be processed appropriately and then it should be checked.” A reader cannot identify the file or tell whether the operation worked.

**Try this** — Rewrite that instruction for a sample export. Name the file, give the action and specify the visible result. Run the optional checker on both drafts.

**Expected result** — “Open `sample.csv`. Check that the first row contains Name and Date.” The reader can identify an incorrect header without knowing who wrote the original instruction.

**Watch for this** — The checker flags selected patterns. It cannot certify ASD-STE100 compliance or verify whether those are the right column names. Check the procedure against a real example.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part writing-standard

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Open the writing skill for the detailed rules. Use the checker separately when desired. In Adaptive Communication, start a prompt with `/register steps` for Strict or `/register doc` for Flavored.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py writing-standard`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../writing-standard.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Detailed writing rules](../../../modules/writing-standard/writing-standard.SKILL.md) · [Technical guide](../../../modules/writing-standard/README.md)

## Configure

Choose Strict for instructions or Flavored for technical prose. Record the terms that must stay consistent. Check a sample before applying the rules to a manual.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part writing-standard --mode watch

## What connects

- **Data flow** — Draft → clearer prose and lint findings.
- **Host requirements** — Markdown. Python for the optional linter.

## Check the result

Run the linter on one deliberately vague paragraph and a corrected version.

## Remove it

Unlink the skill and any lint step.

## Origin

StarLotus writing guidance inspired by Simplified Technical English. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
