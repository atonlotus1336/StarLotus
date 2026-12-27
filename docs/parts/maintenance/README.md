# Verified Maintenance

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Make routine upkeep conditional on recovery

**What it is**

Verified Maintenance is a tool for scheduling improvement reviews around a successful backup and a human decision. It defines when analysis may begin and when maintenance should stop.

**How it upgrades your harness**

Your harness can skip a risky maintenance cycle if recovery is uncertain. You get an opportunity to inspect the proposed work before it changes your setup. A working backup process remains a prerequisite.

<a href="../figures/maintenance.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/maintenance-mobile.webp">
    <img src="../figures/maintenance.webp" alt="What happens when a backup fails? At 2 a.m. the maintenance job checks the 1:58 a.m. backup. A schedule can start a check. A person still decides whether to accept a change." width="100%">
  </picture>
</a>

## The backup failed at 1:58 a.m. What happens at 2?

At 2 a.m. a maintenance job is due to inspect an agent's recent performance and propose improvements. Without a usable recovery point, even a good suggestion could be hard to undo.

**Verified Maintenance** makes the backup result part of the decision to start.

| Evidence available at 2 a.m. | What the scheduled job should do |
|---|---|
| Backup failed | Stop and report the failure. |
| A file exists but the backup result is missing | Hold the job until a successful backup can be verified. |
| The required backup succeeded | Run the analysis in an isolated work area and produce a report for review. |

A daily, weekly or monthly schedule gives the job a chance to run. It never grants permission to change the live system.

The pack supplies maintenance rules and templates. Connect them to your own backup process and scheduler. A useful first rehearsal is to feed the job a simulated failure and check that it leaves the work area untouched.

## Install

Review the maintenance templates. Provide your own backup command, sandbox and scheduler. Run both outcomes manually before enabling the first recurring window.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part maintenance

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py maintenance`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../maintenance.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/verified-maintenance/README.md)

## Configure

Choose the backup evidence, review owner and recovery procedure. Test with missing backup evidence and confirm that the change stops.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part maintenance --mode watch

## What connects

- **Data flow** — Backup result and schedule → permitted analysis or a blocked run.
- **Host requirements** — A local backup command, scheduler and isolated work area.

## Check the result

Simulate a failed backup. The maintenance task must stop.

## Remove it

Remove the maintenance schedule without changing backup jobs.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
