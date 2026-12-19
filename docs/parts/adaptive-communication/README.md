# Adaptive Communication Layer

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Select a reply style per turn and share preferences across hosts.

Choose this bundle when one agent needs to answer brief status questions, explain decisions, write procedures and edit prose. The router selects a style for the current message. Caveman shortens conversational answers. Humanizer edits for voice. The writing standard helps people follow technical instructions.

## Try it on a small example

**Before** — Every answer uses the same tone. A status check becomes an essay while a setup procedure omits the check that would tell a beginner they succeeded.

**Try this** — Send “Is it ready?”, “How do I install this?” and “Draft a report” as separate prompts. Inspect the selected guidance before judging the rendered messages.

**Expected result** — On a fresh Auto configuration, expect Ultra, Strict steps and Flavored prose in order. The host receives a short instruction for each accepted user turn. It should keep that instruction out of subsequent turns.

**Watch for this** — If the guidance changes but the replies never do, inspect the host integration. A saved Off preference suppresses hints. The standard bridge ignores tool events and rejected requests.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part adaptive-communication

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

Included dependencies — [Reply Register Router](../reply-register/README.md), [Caveman](../caveman/README.md), [Humanizer](../humanizer/README.md), [Writing Standard](../writing-standard/README.md).

### How to use it

Choose the communication profile for all four components. With the SDK installed alongside the router, consume `reply_hint` once per reply. A standalone client must provide its own prompt hook or wrapper.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py adaptive-communication`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../adaptive-communication.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Selection rules](../reply-register/README.md) · [Technical guide](../../../modules/adaptive-communication/README.md)

## Configure

Start with Auto. Try a short answer, a procedure and an editing request. Disable individual styles when you want to keep the other routes available.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
