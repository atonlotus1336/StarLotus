# Reasoning Effort

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Decide how much investigation a task deserves

**What it is**

Reasoning Effort is a guide for scaling investigation to uncertainty, consequences and the cost of reversing a mistake. It helps an agent decide when to answer directly and when to gather more evidence.

**How it upgrades your harness**

Routine edits take fewer unnecessary steps, while risky or ambiguous work gets more scrutiny. This is useful when one assistant handles both quick questions and changes to important systems. It does not set a provider's billing limits.

<a href="../figures/reasoning-effort.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/reasoning-effort-mobile.webp">
    <img src="../figures/reasoning-effort.webp" alt="How much investigation is enough? Two changes take one line each. The consequences differ. Spend more time where a mistake could expose someone’s work." width="100%">
  </picture>
</a>

## How much investigation does a one-line change deserve?

“Rename the Save button” and “change the default sharing permission” might each take one line of code. The second change can expose documents to the wrong people. Counting lines gives you a poor estimate of how carefully to proceed.

**Reasoning Effort** helps the assistant decide when to slow down. For the button, open the screen and check the new label. For sharing, first work out who should see an existing document, a new one and one shared with a guest. Test each case with disposable accounts.

Three questions help you decide how much to check.

- What would an error cost?
- Which facts are still assumptions?
- How easily could someone spot and reverse a mistake?

Some clients expose a model setting for effort. In a plain chat, use the questions to decide which checks to request. The guide works either way.

## Install

Add the guide to your project as an on-demand reference. Map its intent to controls your client actually supports. Pair with Reasoning Shapes if you also need a repeatable method.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reasoning-effort

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py reasoning-effort`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../reasoning-effort.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Reasoning methods](../reasoning-shapes/README.md) · [Technical guide](../../../docs/REASONING-EFFORT.md)

## Configure

Choose a routine task and a risky one. Set a higher verification requirement for the risky task and check whether the agent explains the difference.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reasoning-effort --mode watch

## What connects

- **Data flow** — Task and risk → recommended reasoning depth.
- **Host requirements** — A model that can follow instructions.

## Check the result

A formatting edit and a risky migration get different plans.

## Remove it

Remove the guidance.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
