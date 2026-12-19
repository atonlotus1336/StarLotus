# Caveman

[All parts](../README.md) · Adaptive communication · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Shorten replies with Lite, Full or Ultra while preserving warnings.

Use Caveman when the reader already knows the context and needs a quick answer. Lite keeps full sentences. Full permits short phrases. Ultra aims for one line when that is enough. Choose the smallest version that preserves what the reader needs to decide.

## Try it on a small example

**Before** — “I am happy to let you know that the build process has now completed successfully, although we are still waiting for the Windows check.”

**Try this** — Give the example to the agent. Ask for Lite and then Ultra. Compare both versions with the original facts. Imagine the reader is deciding whether to release.

**Expected result** — Lite might say “The build passed. The Windows check is pending.” Ultra might say “Build passed. Windows pending.” Neither implies that every check passed.

**Watch for this** — Reject an answer that drops a warning, an approval request, a command or a material uncertainty. When a beginner needs a procedure, use complete steps.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part caveman

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Read the skill directly in a chat or attach it to the project instructions. With the reply router enabled, begin a prompt with `/caveman lite`, `/caveman full` or `/caveman ultra`.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py caveman`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../caveman.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/adaptive-communication/caveman/SKILL.md)

## Configure

Start with Lite for concise sentences. Try Full or Ultra on low-risk updates. Check that required warnings, commands and confirmations survive compression.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part caveman --mode watch

## What connects

- **Data flow** — Draft or request to revised prose.
- **Host requirements** — A client that reads Markdown.

## Check the result

Ask for an ultra-short update on a partial build. Pending checks must remain visible.

## Remove it

Remove the skill pointer.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
