# ICM Workspace

[All parts](../README.md) · Context management · **Pilot example**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Separate the context for each stage of a project

**What it is**

ICM Workspace is a folder and handoff convention. It separates project-wide instructions from the material needed for a particular stage, such as drafting, review or delivery.

**How it upgrades your harness**

A fresh agent can tell what it should read, what it should produce and who takes over next. This reduces repeated background reading and keeps abandoned drafts out of later decisions. The supplied pilot shows a layout you can adapt.

<a href="../figures/icm.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/icm-mobile.webp">
    <img src="../figures/icm.webp" alt="How much should a reviewer read? The same project contains research, drafts and review notes. Leave unrelated research closed. Return a suggestion without editing." width="100%">
  </picture>
</a>

## Give the reviewer a smaller desk

An author needs drafts, background notes and a brief. A reviewer may need just one paragraph and the evidence behind it. Loading both sets of instructions can leave the assistant rewriting a draft it was only asked to check.

**ICM** stands for Interpretable Context Methodology. It organizes the project by stage. A short entry file tells the assistant which stage is active and where to go next.

```text
START.md
└─ 01-review/README.md     Read the review rules
   └─ draft.md             Check the claim against those rules
```

In the included release-note exercise, the draft promises CSV and PDF imports. The review rules confirm CSV alone. The reviewer suggests “The import tool accepts CSV” and sends the suggestion back to the author. The original file stays intact.

The Master Index helps find a workflow. ICM controls which part of that workflow the reader sees next. Folder organization alone cannot restrict file access.

## Install

Copy the sample workspace intact so relative links keep working. Point a test session at its START file. Change one stage at a time before applying this pattern to your project.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part icm

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py icm`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../icm.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Open the sample workspace](../examples/icm-demo/START.md) · [Worked example](../examples/icm.md)

## Configure

Set the project entry point and active stage. Give that stage only its required inputs and one next step. Keep draft and review material separate.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
