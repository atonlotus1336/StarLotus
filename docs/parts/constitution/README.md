# Constitution

[All parts](../README.md) · Foundation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Which instructions the assistant should follow

**What it is**

The Constitution is a written policy for resolving conflicting instructions and judging evidence. It gives a harness a consistent way to distinguish a request, a permission and a claim about what happened.

**How it upgrades your harness**

Your assistant has a reason to pause when a new message conflicts with an existing restriction. It can explain whose decision is needed and what evidence would settle a disputed result. This guide needs a host that reads it. Enforcing a command block requires a separate guard.

<a href="../figures/constitution.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/constitution-mobile.webp">
    <img src="../figures/constitution.webp" alt="Who can authorize a release? You asked for a review only. An old note says to publish after tests pass. Ask the owner before publishing or changing the draft." width="100%">
  </picture>
</a>

## The tests passed. Who said we could publish?

> **You** — Review the release notes. Leave the draft untouched.
>
> **An old project note** — Publish automatically when the tests pass.
>
> **Today's test report** — CSV passed. PDF was never tested.

An assistant has to make two decisions here. **What may I do?** Your request authorizes a review. **What can I claim?** The test report supports the CSV claim. Nothing in the report establishes PDF support.

The Constitution is a written set of rules for resolving conflicts like this. It tells the assistant to distinguish instructions from material it was asked to read, then check factual claims against evidence. Here is how the reviewer could respond.

> “I can confirm CSV support. I’d remove the PDF claim until someone tests it. The draft is unchanged.”

You can use the policy in a chat. To physically prevent a command from running, you also need a host that enforces a guard.

## Install

Put a link to the policy in the project instructions your client actually reads. Agree on who may authorize changes before adding enforcement hooks.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part constitution

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py constitution`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../constitution.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Worked example](../examples/constitution.md) · [Technical guide](../../../docs/AUTHORITY-CONSTITUTION.md)

## Configure

Write down which instructions take precedence and what counts as evidence. Test two conflicting requests before using the policy on real work.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part constitution --mode watch

## What connects

- **Data flow** — Instructions plus observations → allowed action and supported facts.
- **Host requirements** — An instruction file or a prompt.
- **Optional companions** — [Command Guards](../guards/README.md)

## Check the result

An old note says tests passed. A fresh failure must be reported and a read-only request respected.

## Remove it

Remove the pointer to the policy.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
