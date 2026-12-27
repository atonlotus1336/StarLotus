# Machine Roles

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Assign each machine a clear responsibility

**What it is**

Machine Roles is a local configuration tool for describing where data lives, where jobs run and which machine accepts connections. Its inspector can also summarize an existing run trace.

**How it upgrades your harness**

The harness can distinguish the machine responsible for storage from a machine that only performs work. This helps you spot conflicting ownership before moving a task between computers. A role file alone does not start a service or grant access.

<a href="../figures/topology.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/topology-mobile.webp">
    <img src="../figures/topology.webp" alt="Can the laptop sleep during an export? Follow the job from the device that starts it to the machine that finishes it. The laptop can sleep only if the runner can still reach the files it needs." width="100%">
  </picture>
</a>

## Can I close my laptop and leave the job running?

Yes, if another machine already runs the job and can reach everything it needs. Moving just the chat window leaves the work on the laptop.

**Machine Roles** helps you draw that boundary before installing anything. Consider a designer who starts a long export from a laptop and checks the result on a phone.

```
Phone or laptop      →      Always-on computer      →      Project storage
Starts a request            Runs the export                Holds inputs and results
```

Walk the path with the laptop asleep. Can the always-on computer still open the source file? Can it save the result somewhere the phone can reach? If the only copy sits on the sleeping laptop, you have found the dependency to fix.

For one computer, all three roles can live together. Split them only when you need a practical benefit such as overnight work. These templates help assign responsibilities. You arrange the storage and network access.

### Check the handoff with Execution Inspector

From the root of the full kit or the Machine Roles pack, try the built-in example.

[PowerShell or bash]

    python -B modules/topology/inspect-runs.py --demo

The first worker starts. The second is refused. The inspector returns `HOLD` and exit code 1. Find the first worker's result or confirm that it stopped before trying again. This report cannot authorize a retry.

To check two role files without contacting either machine, run these commands in a scratch folder containing the pack. Use fresh output names.

[PowerShell or bash]

    python -B modules/topology/configure-topology.py --role solo --machine-id studio --output studio.json
    python -B modules/topology/configure-topology.py --role second-pc --machine-id helper --output helper.json
    python -B modules/topology/inspect-runs.py --machine studio.json --machine helper.json

Expect two machines, one storage owner and zero enabled profiles. Duplicate names, missing owners, two owners and policy changes such as turning off gateway authentication fail the check. A layout check leaves the files untouched. Verify connectivity and access separately from each machine.

### Inspect one run from your host

Save one run as UTF-8 JSON Lines, one event per line, in `run.jsonl`. Keep prompts, file paths, credentials and user text out of this export. The host must provide the events. The inspector never connects to a running assistant.

```jsonl
{"ms":0,"event":"model","machine":"studio","tokens_in":120,"tokens_out":16}
{"ms":45,"event":"tool","machine":"helper"}
{"ms":80,"event":"review","machine":"studio"}
```

[PowerShell or bash]

    python -B modules/topology/inspect-runs.py --events run.jsonl --machine studio.json --machine helper.json

Expect three events over 80 ms, one tool call and one review. Omit the machine flags for a timeline alone. Use nondecreasing whole milliseconds. Machine aliases are optional. When role files are supplied each event alias must match a declared machine. Use letters, digits, underscores or hyphens for aliases and worker IDs, up to 64 characters.

- Use `model`, `tool`, `review` or `error`. Only model events take optional nonnegative integer token counts. Missing counts contribute zero.
- For worker events include a unique `worker` alias per attempt. Record `request`, then `deny` or `start`. After a start record `finish`. Use `unknown` when a request or running worker loses contact.
- The report shows totals and the latest 20 event types and times. Exit 0 means the report contains no hold, including the case where every request was denied before starting. Exit 1 means a partial, pending, uncertain or errored run needs attention. Exit 2 means invalid input. Check the event order, unexpected fields, the 10,000-event limit and the 2 MB limit per file.

## Install

Build an [offline operations snapshot](../../CONNECTED.md#5-read-an-operations-snapshot) from project verification reports to compare modes, local checks and elapsed times by host.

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
