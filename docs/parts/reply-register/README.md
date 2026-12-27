# Reply Register Router

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Choose the right reply style for the current request

**What it is**

The Reply Register Router is the selector inside the communication layer. It interprets a request and your settings to recommend a style such as a short update, explanation, procedure or document.

**How it upgrades your harness**

A harness can adapt the amount and organization of detail to the reader's task. Use this part alone if you want a style decision for each turn and already have your own writing guides.

<a href="../figures/reply-register.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/reply-register-mobile.webp">
    <img src="../figures/reply-register.webp" alt="Which style wins when two cues match? Consider the request “Write a report with a checklist.” The host receives a writing hint. The task and permissions stay unchanged." width="100%">
  </picture>
</a>

## Which wins when I ask for a report with a checklist?

A **register** is the style of one reply. In Auto, the built-in router scans the first 2,048 characters of the trimmed request for English patterns. The first matching rule wins.

Consider “Write a report with a checklist.” Both *report* and *checklist* are clues. The procedure rule runs first, so the router suggests numbered instructions. Remove “with a checklist” and the document rule wins. You can also ask for `/register doc` at the start of an enabled turn.

## Which rule wins?

Saved Off and unreadable preferences suppress hints. An explicit register at the start of an enabled turn takes priority over automatic selection. Leading phrases such as “one word” and “briefly” can also request shorter replies.

| Auto checks in order | Example | Selected guidance |
|---|---|---|
| 1. Procedure | How do I install this? | Strict steps |
| 2. Document | Draft a report | Flavored technical prose |
| 3. Editing | Humanize this paragraph | Humanizer |
| 4. Explanation | Why did this happen? | Plain sentences |
| 5. Short confirmation | Is it ready? | Caveman Ultra |
| 6. Status or continuation | Quick update | Caveman Full |
| 7. No match | Inspect the import logs | Caveman Lite |

A one-turn override leaves the saved preference intact.

The built-in choice runs locally. A host may supply a different classifier.

### Two switches called Watch

The router's **Watch** tells you which style it would have chosen and still gives the model a Lite hint. The SDK's **Pack Watch** reports a match without sending that hint. To silence style hints, use the router's **Off** setting.

## Install

Choose the router alone for built-in hints. Follow the communication guide for the command line and preferences. Use the bundle if you also want the complete writing and editing skills.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reply-register

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py reply-register`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../reply-register.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Bundle guide](../adaptive-communication/README.md) · [Technical guide](../../../modules/adaptive-communication/README.md)

## Configure

Choose a default style per host or use Auto. Check how one explicit request changes the reply and verify that the next turn returns to your saved preference.

This setting changes project guidance. The reply router has its own Watch setting that still sends a Lite hint. Project `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reply-register --mode watch

## What connects

- **Data flow** — User message and settings to a per-turn hint.
- **Host requirements** — Python 3.11+ and a per-turn context hook or prompt wrapper.
- **Optional companions** — [Writing Standard](../writing-standard/README.md), [Caveman](../caveman/README.md), [Humanizer](../humanizer/README.md)

## Check the result

Run verify.py with Python 3.11 or later. Off must return an empty hint.

## Remove it

Set the mode to off and disconnect the host callback.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
