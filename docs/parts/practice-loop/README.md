# Practice Loop

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Turn saved material into something you can practice

**What it is**

Practice Loop is a learning tool that proposes a small exercise from material you select. It is intended for the person learning a skill, who decides whether to try the suggestion.

**How it upgrades your harness**

A harness can help you apply a lesson and check the result during a later session. Choose it when your collection of useful transcripts is growing faster than your opportunities to practice.

<a href="../figures/practice-loop.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/practice-loop-mobile.webp">
    <img src="../figures/practice-loop.webp" alt="Can a saved tutorial change a habit? Try a ten-minute exercise before adopting a new review routine. Keep the exercise, revise it or skip it. A suggestion never enables itself." width="100%">
  </picture>
</a>

## One experiment worth trying this week

You save a tutorial about checking a document for unsupported promises. The following week you find the link again, but you still haven't tried the technique.

**Practice Loop** filters selected material and produces a digest of experiments you can accept or skip. An entry could look like this.

> **Ten minutes · Find the unsupported claim**
>
> Pick an old release note. Underline every promise. Put a test result beside each one. Rewrite the sentence with the weakest support.
>
> **Keep this technique if** you find a claim you would have missed in an ordinary reread.

You can skip that exercise and keep working. The digest never installs a skill, changes the agent's behavior or writes a new memory.

If you already performed a useful technique repeatedly, Recipe Miner can help turn those past sessions into a draft skill. Practice Loop is for deciding what to learn next.

## Install

Start with the included fixtures and the practice-loop README. Review the configured model and data source before processing real transcripts. Scheduling a digest is optional.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part practice-loop

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py practice-loop`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../practice-loop.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../practice-loop/README.md)

## Configure

Pick a learning goal, an example and a success check. Let the learner decline a practice task without affecting the main workflow.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part practice-loop --mode watch

## What connects

- **Data flow** — Selected transcript → reviewed learning suggestion.
- **Host requirements** — Python and selected source material.

## Check the result

Run the included fixtures. No suggestion should enable itself.

## Remove it

Stop the scheduled or manual run.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
