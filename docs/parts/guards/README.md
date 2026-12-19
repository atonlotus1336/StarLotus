# Command Guards

[All parts](../README.md) · Safety and governance · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Check potentially destructive commands before they run.

Choose Command Guards if a host can intercept a proposed action before it runs. The gate compares the action with a policy. The host must honor the decision. A client that displays a warning but sends the command anyway provides no enforcement.

## Try it on a small example

**Before** — An agent promises to ask before removing files. A tool request can still reach the executor without anyone checking it.

**Try this** — Run the supplied dry-run fixtures. Then use a harmless mock executor that counts calls. Submit one known blocked fixture and a permitted control from the test suite.

**Expected result** — The blocked request produces a reason and the counter stays at zero. The allowed control proves the mock was connected. No file needs to be removed to test the boundary.

**Watch for this** — Disconnect the gate in the test harness. Check how your host handles a missing decision before allowing sensitive actions. A passing policy suite alone cannot prove this behavior.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part guards

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Start with the self-test in the linked README. Attach a pre-execution hook in a disposable project. Keep the original policy so you can compare decisions after edits.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py guards`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../guards.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/guards/README.md)

## Configure

Set the protected paths and command classes in the policy. Run the supplied dry-run tests, then connect the host's pre-action hook. A written reminder cannot enforce a block.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part guards --mode watch

## What connects

- **Data flow** — Proposed action → allow, ask or deny.
- **Host requirements** — Python and a host that can stop an action before execution.

## Check the result

Run the included dry-run gate tests, then verify a simulated denial stops dispatch in the host.

## Remove it

Remove the hook registration and verify the host’s previous protections.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
