# Methodology Charter

[All parts](../README.md) · Foundation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## A repeatable way to finish work

**What it is**

The Methodology Charter is a working agreement for how an assistant takes a task from a request to a checked result. It sets expectations for planning, scope, verification and handoff.

**How it upgrades your harness**

When you switch models or pick up a task tomorrow, you can see what the previous agent tried, what passed and what remains uncertain. Use it when an answer that says “fixed” often leaves you doing the verification yourself.

<a href="../figures/methodology.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/methodology-mobile.webp">
    <img src="../figures/methodology.webp" alt="How do you prove a bug is fixed? A customer’s name looks wrong after a CSV export. Report the observed result and identify any apps you did not test." width="100%">
  </picture>
</a>

## What counts as proof that a bug is fixed?

A customer called Zoë opens a spreadsheet and sees “ZoÃ«”. You ask your agent to fix the export. It replies, “I updated the exporter.” You still don't know what Zoë will see.

The **Methodology Charter** gives you a way to agree on the work before the first edit. For this bug, a useful agreement fits in a few lines.

1. Reproduce the problem with one fictional row containing `Zoë`.
2. Save the row as CSV, read the saved file back and compare the name character by character.
3. Open the file in the same spreadsheet application the customer uses.

If the agent can only do the first two, its report should say “The saved file reads back as Zoë. I could not check the spreadsheet application.” That last sentence tells the next person exactly what remains.

Use the Charter to plan the checks. Use Goalposts when those checks must survive retries or a change of agent.

## Install

Link the charter beside your task instructions. For the first task, agree on the smallest output, one acceptance check and the reason to stop.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part methodology

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py methodology`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../methodology.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../docs/METHODOLOGY-CHARTER.md)

## Configure

Choose a deliverable and a check that proves it works. State who accepts the result and which failures should stop the task.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part methodology --mode watch

## What connects

- **Data flow** — Task and constraints → plan, evidence and open questions.
- **Host requirements** — An instruction file or a prompt.

## Check the result

A sample report distinguishes completed checks from untested claims.

## Remove it

Remove the charter reference.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
