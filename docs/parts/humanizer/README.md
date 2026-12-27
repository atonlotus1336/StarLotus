# Humanizer

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Edit a draft for the person who will read it

**What it is**

Humanizer is a prose editing guide. It helps an agent replace generic phrases with concrete language, choose a voice that suits the audience and preserve the author's meaning.

**How it upgrades your harness**

You get a revision that sounds appropriate for its reader while keeping dates, facts and uncertainty intact. Choose it when a draft is accurate but sounds mechanical, especially if softening the tone might accidentally create a promise.

<a href="../figures/humanizer.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/humanizer-mobile.webp">
    <img src="../figures/humanizer.webp" alt="Can we promise delivery on Friday? The part still needs inspection and the shipping date is uncertain. Keep the condition and uncertainty. Shipping and delivery are different events." width="100%">
  </picture>
</a>

## Make a delay sound human without promising a delivery date

A customer asks when a replacement part will arrive. Here is the draft.

> It is anticipated that dispatch of the replacement component may occur on Friday, subject to successful completion of inspection.

A clearer version keeps the uncertainty where the customer can see it.

> We may ship the replacement on Friday if it passes inspection.

“Your part will arrive Friday” is warmer and shorter. It also changes **may** to **will**, turns shipping into delivery and drops the inspection requirement. That edit creates a promise the original author never made.

**Humanizer** helps an assistant edit a draft for a particular reader. Give it the original text, identify who's speaking and flag any claims or quotations that must stay intact. Compare dates, numbers, sources and certainty before using the revision.

## Install

Use the skill as a standalone editing instruction. In a connected router, begin a single request with `/register humanize`. Include the text and name the intended audience.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part humanizer

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py humanizer`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../humanizer.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/adaptive-communication/humanizer/SKILL.md)

## Configure

Choose a sample paragraph, mark facts and quotations that must stay intact, then compare the edited text with the original for changes in meaning.

This setting changes project guidance. The reply router has its own Watch setting that still sends a Lite hint. Project `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part humanizer --mode watch

## What connects

- **Data flow** — Draft or request to revised prose.
- **Host requirements** — A client that reads Markdown.

## Check the result

Edit a forecast. Confirm the result remains uncertain.

## Remove it

Remove the skill pointer.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
