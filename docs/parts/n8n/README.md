# n8n Workflows

[All parts](../README.md) · Infrastructure and automation · **Templates**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Attach workflow automation to a selected agent or service.

Use n8n when a schedule or event should move data between services. A trigger starts a workflow. Each step receives fields from the previous one. The kit gives you integration templates and checks. You supply the running workflow service and choose what can be delivered.

## Try it on a small example

**Before** — A scheduled draft job is marked successful even though the article body never reached the next step.

**Try this** — Make a test workflow with a manual trigger, a sample title and an empty article body. Send the result to a local inspection step. Keep schedules and publishing disabled. Repeat with a complete draft.

**Expected result** — The incomplete draft stops before delivery. The complete one reaches the inspection step with the expected title and body. You can inspect the fields without publishing anything.

**Watch for this** — A successful connection test only proves the binding responded. Check the content and intended destination separately before enabling a real delivery step.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part n8n

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Read the integration template and choose a test instance. Connect credentials through your own instance. The supplied files do not contain your workflows, platform accounts or a publishing schedule.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py n8n`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../n8n.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../n8n-integration/README.md)

## Configure

Import into a disabled test workflow. Replace placeholder endpoints, select local credential references and run a manual test before enabling triggers.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part n8n --mode watch

## What connects

- **Data flow** — Approved workflow event → validated endpoint request.
- **Host requirements** — An n8n instance and locally configured credentials.

## Check the result

Verify a test binding with publishing disabled.

## Remove it

Disable the workflow and remove the test binding.

## Origin

StarLotus template for external n8n. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
