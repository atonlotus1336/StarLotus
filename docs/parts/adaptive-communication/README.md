# Adaptive Communication Layer

[All parts](../README.md) · Adaptive communication · **Pack**

Select a reply style per turn and share preferences across hosts.

Choose this bundle when one agent needs to answer brief status questions, explain decisions, write procedures and edit prose. The router selects a style for the current message. Caveman shortens conversational answers. Humanizer edits for voice. The writing standard helps people follow technical instructions.

## Try it on a small example

**Before** — Every answer uses the same tone. A status check becomes an essay while a setup procedure omits the check that would tell a beginner they succeeded.

**Try this** — Send “Is it ready?”, “How do I install this?” and “Draft a report” as separate prompts. Inspect the selected guidance before judging the rendered messages.

**Expected result** — On a fresh Auto configuration, expect Ultra, Strict steps and Flavored prose in order. The host receives a short instruction for each accepted user turn. It should keep that instruction out of subsequent turns.

**Watch for this** — If the guidance changes but the replies never do, inspect the host integration. A saved Off preference suppresses hints. The standard bridge ignores tool events and rejected requests.

## How to use it

Choose the communication profile for all four components. With the SDK installed alongside the router, consume `reply_hint` once per reply. A standalone client must provide its own prompt hook or wrapper.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py adaptive-communication`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../adaptive-communication.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Selection rules](../reply-register/README.md) · [Technical guide](../../../modules/adaptive-communication/README.md)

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
