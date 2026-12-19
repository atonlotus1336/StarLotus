# Verified Maintenance

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Gate periodic improvement work on a successful backup and human review.

Choose this policy for scheduled improvement work that must begin from a recoverable state. A maintenance window first checks for a successful backup. Analysis runs in an isolated area and produces a report for a person to review. Daily, weekly and monthly describe opportunities to run checks.

## Try it on a small example

**Before** — A scheduled cleanup changes files before anyone notices that the latest backup failed.

**Try this** — Use a simulated backup command that reports failure. Check whether the analysis step starts. Repeat with a successful test checkpoint and inspect where the proposed changes are written.

**Expected result** — The failure stops the maintenance window. The successful case produces a report in the test area. Applying changes remains a separate human decision.

**Watch for this** — A checkpoint receipt cannot demonstrate that every file is restorable. Test recovery separately. This policy does not supply a backup destination, snapshot rotation or storage quota.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part maintenance

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Review the maintenance templates. Provide your own backup command, sandbox and scheduler. Run both outcomes manually before enabling the first recurring window.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py maintenance`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../maintenance.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/verified-maintenance/README.md)

## Configure

Choose the backup evidence, review owner and recovery procedure. Test with missing backup evidence and confirm that the change stops.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
