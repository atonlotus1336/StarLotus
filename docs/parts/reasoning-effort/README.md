# Reasoning Effort

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Match the amount of analysis to uncertainty and risk.

Use this guide to decide how much investigation a task deserves. Ask what a mistake would cost, how many assumptions remain and how easy the result is to check. A host may offer a model setting or only accept written guidance. The same words can have different effects in different clients.

## Try it on a small example

**Before** — The agent spends several minutes debating a heading and accepts a database migration after one quick read.

**Try this** — Compare “correct this spelling” with “change the format of saved records”. Ask for the smallest sufficient check and the most important unresolved question for each.

**Expected result** — A spelling comparison can settle the first task. The second needs representative data, compatibility checks and a recovery plan. The extra effort has a specific purpose.

**Watch for this** — If the host exposes no reasoning setting, check the proposed verification steps. A longer response alone tells you little about the work performed.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part reasoning-effort

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Add the guide to your project as an on-demand reference. Map its intent to controls your client actually supports. Pair with Reasoning Shapes if you also need a repeatable method.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py reasoning-effort`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../reasoning-effort.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Reasoning methods](../reasoning-shapes/README.md) · [Technical guide](../../../docs/REASONING-EFFORT.md)

## Configure

Choose a routine task and a risky one. Set a higher verification requirement for the risky task and check whether the agent explains the difference.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
