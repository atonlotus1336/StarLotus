# n8n Workflows

[All parts](../README.md) · Infrastructure and automation · **Templates**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Connect agent work to scheduled or event-driven workflows

**What it is**

The n8n pack supplies integration templates and connection checks for a separate workflow service. A workflow can collect data, call an agent for one step and pass its output to a later step for review.

**How it upgrades your harness**

You can turn a recurring manual handoff into a repeatable process with visible inputs and outputs. The templates let you test the connection and inspect a draft before you enable a schedule or delivery. You supply the n8n service.

<a href="../figures/n8n.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/n8n-mobile.webp">
    <img src="../figures/n8n.webp" alt="Should the editor get a notification? At 8 a.m. a workflow requests a blog draft and checks the article body. Test with a manual trigger before enabling a schedule. Publishing is separate." width="100%">
  </picture>
</a>

## How does an idea become a blog draft at 8 a.m.?

At 8 a.m. you want a blog draft ready for review. You could open a chat, ask for a draft, copy it into your editor and send yourself a reminder. **n8n can do those handoffs on a schedule.** The agent writes the article. You still decide whether to publish it.

Here is a workflow you could build in n8n. Each box is a step, called a *node*.

```
8 a.m. timer → Ask the agent for a draft → Is the article body present?
                                           ├─ Yes → Save as draft → Notify the editor
                                           └─ No  → Flag the missing text and stop
```

Suppose the editor gets a title and an empty page. Open the run and inspect the output of the writing step. If that step produced text, check which field the save step reads. If it produced nothing, investigate the writing step. Either way, inspect the body check too. Which field did it test, and which branch ran? An empty article should never have reached Save.

### What you get from StarLotus

The pack contains a **connection template** and two scripts that check access to the n8n API. A `LIVE` result means the API answered. It says nothing about today's draft. You supply the n8n instance and build the workflow.

To try it without publishing, replace the timer with a manual trigger and the last steps with a local preview. Run once with a title alone and once with a full article. Only the second draft should reach the preview.

## Install

Start with the [connection template](../../../n8n-integration/N8N-INTEGRATION-TEMPLATE.md). You need a running n8n instance. The kit supplies no workflow to import. Keep your real addresses and keys in private local settings.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part n8n

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py n8n`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../n8n.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../n8n-integration/README.md)

## Configure

Set the address of your test instance and the path to its API key file. Run `verify-n8n-binding.ps1` in PowerShell or `verify-n8n-binding.sh` in Bash. Build your draft example separately in n8n with publishing disabled.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part n8n --mode watch

## What connects

- **Data flow** — The verification script asks your instance for its workflow list. Your own workflow controls where the draft goes.
- **Host requirements** — An n8n instance and locally configured credentials.

## Check the result

Check API access first. Then inspect both paths through the example workflow. An empty article must stop before the save step.

## Remove it

Disable the workflow and remove the test binding.

## Origin

StarLotus template for external n8n. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
