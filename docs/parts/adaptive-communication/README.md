# Adaptive Communication Layer

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Give connected assistants a consistent writing policy

**What it is**

The Adaptive Communication Layer is a set of tools and writing guides for choosing how an assistant should respond on each turn. It combines a style selector with your preferences and guidance for concise replies, procedures and prose.

**How it upgrades your harness**

You can move from a quick status check to a detailed manual without repeating your style preferences. A connected host can apply the selection automatically. An instruction-only host needs to read and follow the supplied guidance.

<a href="../figures/adaptive-communication.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/adaptive-communication-mobile.webp">
    <img src="../figures/adaptive-communication.webp" alt="One incident, three useful replies A spreadsheet import stopped because its header row is missing. The wording changes with the question. The facts stay the same." width="100%">
  </picture>
</a>

## Same incident, three very different replies

An import stopped because the spreadsheet was missing a header row. Consider how the same assistant could respond over the next minute.

> **You** — Quick update.
>
> **Assistant** — Import paused. Header row missing.

> **You** — Why does that matter?
>
> **Assistant** — The first row tells the importer which column holds each field. Without those labels it could put a phone number in the name column.

> **You** — How do I fix it?
>
> **Assistant**
>
> 1. Open a copy of the spreadsheet.
>
> 2. Add the required column names in the first row.
>
> 3. Preview the import and check the first record.

The **Adaptive Communication Layer** chooses a writing style for each message. The Reply Register Router makes the choice. Caveman compresses routine updates, Writing Standard shapes procedures and reports, and Humanizer helps edit existing prose.

A connected host passes a short style instruction to the model. For automatic switching you need a client that uses that instruction. For shorter answers alone, choose Caveman. For manuals alone, choose Writing Standard. The dialogue illustrates the intended effect. The model supplies the actual words.

## Install

The optional [Learning Hooks pack](../learning-hooks/README.md#understand) can add a practice card after an eligible reply. Each profile can use its own deck and counter.

Choose the communication profile for all four components. With the SDK installed alongside the router, consume `reply_hint` once per reply. A standalone client must provide its own prompt hook or wrapper.

Included dependencies — [Reply Register Router](../reply-register/README.md), [Caveman](../caveman/README.md), [Humanizer](../humanizer/README.md), [Writing Standard](../writing-standard/README.md).

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part adaptive-communication

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py adaptive-communication`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../adaptive-communication.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Selection rules](../reply-register/README.md) · [Technical guide](../../../modules/adaptive-communication/README.md)

## Configure

Start with Auto. Try a short answer, a procedure and an editing request. Disable individual styles when you want to keep the other routes available.

This setting changes project guidance. The reply router has its own Watch setting that still sends a Lite hint. Project `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part adaptive-communication --mode watch

## What connects

- **Data flow** — User message and settings to a per-turn hint.
- **Host requirements** — Python 3.11+ and a per-turn context hook or prompt wrapper.
- **Included by the selector** — [Reply Register Router](../reply-register/README.md), [Caveman](../caveman/README.md), [Humanizer](../humanizer/README.md), [Writing Standard](../writing-standard/README.md)

## Check the result

Try a setup question and a draft report. Expect Strict steps and Flavored prose.

## Remove it

Set the mode to off and disconnect the host callback.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
