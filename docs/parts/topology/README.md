# Machine Roles

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Choose which machine owns data, which runs jobs and which serves as a gateway.

Start here when you are deciding where an agent, its data and optional workers should live. A machine role describes what that machine is responsible for. A service address tells a client how to reach the role. Keeping these separate lets you move work without accidentally creating two authoritative stores.

## Try it on a small example

**Before** — A laptop and a server each save decisions to their own copy. Both look current until the next session opens on another machine.

**Try this** — Draw a single-PC installation. Label the machine that owns the data. Add a second machine for worker tasks and draw the path back to the original data owner.

**Expected result** — There is still one authoritative store. The worker has a defined job and service address. You can name which machine must be available for each operation.

**Watch for this** — A test on the server proves only local access. Check connectivity from the intended client before depending on a remote service. Keep administration interfaces private.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part topology

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Generate the disabled solo profile first. Compare the proposed roles with your diagram. Add a second machine only when you can verify access, ownership and a return to the original setup.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py topology`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../topology.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/topology/README.md)

## Configure

Choose which machine owns the data, which runs jobs and which receives requests. Start with one machine and verify each new connection separately.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part topology --mode watch

## What connects

- **Data flow** — Selected role → local machine profile.
- **Host requirements** — Python and explicit machine assignments. One PC is sufficient.
- **Optional companions** — [Worker Identity and Reconnect](../worker-transport/README.md)

## Check the result

Render a disabled solo profile. Confirm there is only one storage owner.

## Remove it

Restore the previous role profile.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
