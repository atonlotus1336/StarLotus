# Recipe Miner

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Turn a successful session into a reusable procedure

**What it is**

Recipe Miner is a local tool that extracts a draft procedure from a completed transcript. A person reviews the steps before adding them to the skills an agent can use.

**How it upgrades your harness**

An assistant can reuse a proven sequence without reconstructing it from a long conversation each time. Reviewing the draft lets you remove one-off details and check that the steps still apply.

<a href="../figures/recipe-miner.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/recipe-miner-mobile.webp">
    <img src="../figures/recipe-miner.webp" alt="How does a repair become a checklist? Several successful spreadsheet repairs used the same sequence. The proposed skill stays inactive until someone reviews and accepts it." width="100%">
  </picture>
</a>

## Turn last week's successful repair into a reusable checklist

Every time a spreadsheet import goes wrong, you work through the same sequence. Inspect the header, check the delimiter, parse a sample and compare the row counts. The useful procedure lives inside a long chat full of unrelated details.

**Recipe Miner** reads a completed agent transcript and looks for sequences of three to six related shell commands. It drafts a candidate skill in a staging folder.

Consider one step from the draft.

> “Check column three for the customer ID.”

That worked last week because the customer ID happened to be in column three. A reviewer can improve the step to “Find the column named `customer_id`. Stop if it is missing or duplicated.”

Run the draft against a file with reordered columns. If it still works, you have evidence for keeping it. You decide whether the skill enters your library.

## Install

Follow the miner README with a transcript you may process. Keep the staging area separate from directories that your client automatically loads.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part recipe-miner

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py recipe-miner`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../recipe-miner.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/recipe-miner/README.md)

## Configure

Choose which completed tasks may supply examples. Keep drafts separate from approved skills and assign a reviewer before promoting a draft.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part recipe-miner --mode watch

## What connects

- **Data flow** — Completed local transcript → staged candidate.
- **Host requirements** — Python and a transcript you may process.
- **Optional companions** — [Master Index](../master-index/README.md)

## Check the result

Run the same transcript twice. Expect one draft and one history entry. Two different procedures with the same theme can now finish on the same day without replacing each other. Review each step against the original result before approving it.

If the miner reports a damaged ledger, keep the original file. Restore a known good copy of `_mined-ledger.json` and compare its entries with existing draft folders before retrying. Deleting the history would also forget rejected suggestions.

## Remove it

Stop the miner. Keep or discard drafts separately.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
