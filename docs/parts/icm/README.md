# ICM Workspace

[All parts](../README.md) · Context management · **Pilot example**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Organize a project into stages so an agent opens only the context needed for the current step.

Use a stage folder when planning, drafting and review need different material. The entry file points to the current stage. That stage names the inputs, instructions and next handoff. This limits how much unrelated material the agent must read and makes the boundary visible to a human.

ICM stands for **Interpretable Context Methodology**. The included pilot asks you to review a draft release note against the evidence for this stage.

## Try it on a small example

**Before** — A reviewer opens every draft and follows an instruction intended for the author.

**Try this** — Open the sample START file. Follow only the review link, read its draft and list the issue to send back. Record which files you opened.

**Expected result** — The reviewer flags the PDF claim, suggests a CSV-only sentence and asks a human to review it. The author keeps control of the next revision.

**Watch for this** — Try an unrelated task from the entry file. Stop if it has no matching stage. Folder structure guides reading and provides no access control.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part icm

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual example. You can also download just the files using the ZIP instructions below.

### How to use it

Copy the sample workspace intact so relative links keep working. Point a test session at its START file. Change one stage at a time before applying this pattern to your project.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py icm`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../icm.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Open the sample workspace](../examples/icm-demo/START.md) · [Worked example](../examples/icm.md)

## Configure

Set the project entry point and active stage. Give that stage only its required inputs and one next step. Keep draft and review material separate.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part icm --mode watch

## What connects

- **Data flow** — Project entry and current stage → scoped instructions, expected input and handoff.
- **Host requirements** — Markdown files and an explicit project entry point.
- **Optional companions** — [Master Index](../master-index/README.md)

## Check the result

Walk from entry to a relevant rule in at most two more reads. An unrelated task should stop at entry.

## Remove it

Remove the pilot entry link. Keep existing project files in place.

## Origin

Inspired by Interpretable Context Methodology and RinDig/icm-architect. Optional manual pilot. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
