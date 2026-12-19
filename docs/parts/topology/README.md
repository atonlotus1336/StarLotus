# Machine Roles

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Can I close my laptop and leave the job running?

Yes, if another machine already runs the job and can reach everything it needs. Moving just the chat window leaves the work on the laptop.

**Machine Roles** helps you draw that boundary before installing anything. Consider a designer who starts a long export from a laptop and checks the result on a phone.

```
Phone or laptop      →      Always-on computer      →      Project storage
Starts a request            Runs the export                Holds inputs and results
```

Walk the path with the laptop asleep. Can the always-on computer still open the source file? Can it save the result somewhere the phone can reach? If the only copy sits on the sleeping laptop, you have found the dependency to fix.

For one computer, all three roles can live together. Split them only when you need a practical benefit such as overnight work. These templates help assign responsibilities. You arrange the storage and network access.

## Install

Generate the disabled solo profile first. Compare the proposed roles with your diagram. Add a second machine only when you can verify access, ownership and a return to the original setup.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part topology

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py topology`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../topology.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/topology/README.md)

## Configure

Choose which machine owns the data, which runs jobs and which receives requests. Start with one machine and verify each new connection separately.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
