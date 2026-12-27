# Reasoning Shapes

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Choose how to work through a difficult decision

**What it is**

Reasoning Shapes is a collection of four problem-solving methods. It gives an assistant ways to compare options, test assumptions and check a proposed answer.

**How it upgrades your harness**

You can ask the assistant to judge alternatives against the same criteria and expose the assumption that could change its conclusion. Pair it with Reasoning Effort when you need to choose both the method and the depth of the work.

<a href="../figures/reasoning-shapes.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/reasoning-shapes-mobile.webp">
    <img src="../figures/reasoning-shapes.webp" alt="Can we reach the station by nine? Four ways to examine the same travel plan. Even unanimous answers need a current timetable." width="100%">
  </picture>
</a>

## Four ways to check a travel plan

You need to reach a station by 9 a.m. The bus is cheap, the train is faster and a taxi is expensive. “Think harder” gives the assistant little direction. A **reasoning shape** specifies how to look for a mistake.

| Method | What the assistant would do |
|---|---|
| Self-consistency | Calculate the latest departure three times independently. Investigate any disagreement. |
| Ensemble | Compare the plan from the perspectives of cost, accessibility and reliability. |
| Tree of Thoughts | List possible routes, discard those arriving after nine, then compare the remaining choices. |
| LATS, a search using feedback | Try a route in a timetable tool, read the result and adjust the next search. |

Three calculations can agree while using yesterday's timetable. When the deciding fact is whether a train runs today, get current evidence. The final method needs a tool or environment that can supply that feedback.

Reasoning Effort answers “how much work?” These four methods answer “what kind of work?”

## Install

Open the linked methods and load one skill into a test chat. Use a small written record of attempts if the task spans several turns.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reasoning-shapes

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py reasoning-shapes`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../reasoning-shapes.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/reasoning-shapes/README.md)

## Configure

Select a method suited to your task. For a comparison, name the alternatives and common criteria. For a verification, specify what could disprove the result.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reasoning-shapes --mode watch

## What connects

- **Data flow** — Problem → candidate answers, evaluation and decision.
- **Host requirements** — A model that can read a selected skill.

## Check the result

Use one method on a known ambiguous case and check whether it flags uncertainty.

## Remove it

Unlink the selected skill.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
