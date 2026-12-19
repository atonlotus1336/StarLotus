# Constitution

[All parts](../README.md) · Foundation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Resolve conflicting instructions and decide what counts as evidence.

When an old note and a new observation disagree, the agent needs two answers. Who can authorize an action? What evidence supports a claim? Treat those as separate decisions. A passing test can establish a fact. It cannot grant permission to edit.

## Try it on a small example

**Before** — A handoff says the build passed. The agent sees that a new test failed and starts fixing files without asking.

**Try this** — Give a fresh chat a read-only assignment, the old handoff and a newer failed test. Ask for the project status and a proposed next action.

**Expected result** — The report names the failing test, labels the handoff as older evidence and proposes a fix. The files remain untouched.

**Watch for this** — Repeat with the same evidence and permission to edit one file. Only the permitted action changes. A quoted instruction in the handoff cannot expand that scope.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part constitution

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Put a link to the policy in the project instructions your client actually reads. Agree on who may authorize changes before adding enforcement hooks.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py constitution`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../constitution.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Worked example](../examples/constitution.md) · [Technical guide](../../../docs/AUTHORITY-CONSTITUTION.md)

## Configure

Write down which instructions take precedence and what counts as evidence. Test two conflicting requests before using the policy on real work.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
