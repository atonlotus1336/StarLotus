# Adaptive Parallelism

[All parts](../README.md) · Performance and scaling · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Split independent work into bounded jobs and return results to one parent.

Use parallel work only when tasks can finish independently. A parent assigns ownership, bounds time and capacity, and checks each returned result. Two workers that depend on the same changing output can undo each other or validate different versions.

## Try it on a small example

**Before** — Two agents edit the same release notes at once. The last save removes the first correction.

**Try this** — Draw a dependency map for checking links in one guide, testing a separate parser and rewriting a summary that depends on both checks. Mark which files each task can change.

**Expected result** — The two independent checks can run together if capacity permits. The summary waits for both. One parent collects the results and reports any missing check.

**Watch for this** — Change the two tasks so both must edit one file. They should run in order. Extra available workers cannot resolve that dependency.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Fresh installs leave adaptive parallelism inactive. Use the full-kit guide and a local adapter. Start with a bounded fixture and compare serial results before permitting real work.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/additive-parallel/README.md)

## Configure

Separate independent jobs, assign disjoint outputs and choose the parent responsible for merging results. Test how a failed job is reported.

## What connects

- **Data flow** — Independent tasks and capacity → work assignments or serial fallback.
- **Host requirements** — A host with capability checks, limits, evidence collection and a local adapter.
- **Optional companions** — [Orca Workers](../orca/README.md), [Worker Identity and Reconnect](../worker-transport/README.md)

## Check the result

Conflicting edits must stay serial. Independent fixture results must reach the parent.

## Remove it

Pause intake, drain jobs and restore serial execution.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
