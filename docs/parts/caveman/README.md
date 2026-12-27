# Caveman

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Shorten routine replies without hiding important details

**What it is**

Caveman is a writing guide with Lite, Full and Ultra levels of compression. It targets filler and repeated explanations while preserving the result, constraints and warnings.

**How it upgrades your harness**

You can scan frequent updates faster and reduce the amount of text an assistant generates. The levels give you a way to request more compression for routine exchanges while keeping safety warnings and consequential decisions explicit.

<a href="../figures/caveman.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/caveman-mobile.webp">
    <img src="../figures/caveman.webp" alt="How short can a useful update get? The export finished, two rows failed validation and the file is private. “Done” would hide the failed rows and the sharing status." width="100%">
  </picture>
</a>

## How short can a status update get before it loses the point?

The export completed, two rows failed validation and the file is still private. Here are three ways Caveman could condense the same update.

| Setting | Sample reply |
|---|---|
| Lite | The export finished. Two rows failed validation. The file is still private. |
| Full | Export complete. Two invalid rows. Still private. |
| Ultra | Exported privately with two invalid rows. |

“Done” is shorter than all three and leaves out the detail that determines what you should do next.

Use Lite for ordinary conversation. Full works well during a series of progress checks. Ultra fits a narrow question when one line is enough. Even at Ultra, the assistant should retain warnings, exact commands, confirmation requests and any detail needed to make a decision.

This skill changes the wording of a reply. The number of searches, tool calls and reviews is a separate cost.

## Install

Read the skill directly in a chat or attach it to the project instructions. With the reply router enabled, begin a prompt with `/caveman lite`, `/caveman full` or `/caveman ultra`.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part caveman

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py caveman`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../caveman.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/adaptive-communication/caveman/SKILL.md)

## Configure

Start with Lite for concise sentences. Try Full or Ultra on low-risk updates. Check that required warnings, commands and confirmations survive compression.

This setting changes project guidance. The reply router has its own Watch setting that still sends a Lite hint. Project `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part caveman --mode watch

## What connects

- **Data flow** — Draft or request to revised prose.
- **Host requirements** — A client that reads Markdown.

## Check the result

Ask for an ultra-short update on a partial build. Pending checks must remain visible.

## Remove it

Remove the skill pointer.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
