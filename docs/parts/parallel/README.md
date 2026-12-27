# Adaptive Parallelism

[All parts](../README.md) · Performance and scaling · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Decide which tasks can safely run together

**What it is**

Adaptive Parallelism is a scheduling library for splitting independent work into bounded jobs. It considers dependencies and capacity while keeping one parent responsible for the combined result.

**How it upgrades your harness**

A harness can run unrelated checks together and keep dependent edits in order. This can reduce waiting without letting two workers overwrite the same work. A serial fallback remains useful when capacity or independence is uncertain.

<a href="../figures/parallel.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/parallel-mobile.webp">
    <img src="../figures/parallel.webp" alt="Which edits can happen together? Three editors are working on one book. The parent checks all returned edits against the same book revision." width="100%">
  </picture>
</a>

## Which parts of a book can three editors work on today?

Three chapters need proofreading. Each editor can check a different chapter. The index, however, depends on the final page numbers.

```text
Proofread chapter 1 ──┐
Proofread chapter 2 ──┼── Finalize pagination ── Build the index
Proofread chapter 3 ──┘
```

**Adaptive Parallelism** lets a parent agent assign independent jobs and collect results. Give each worker its own output, a limit and a way to show it finished. If chapter two comes back incomplete, the other edits remain useful. Pagination still has to wait.

Start with one worker when two jobs edit the same passage or depend on the same unfinished result. Additional workers would create a reconciliation problem.

The full kit includes the coordination logic. Fresh installations leave parallel execution inactive until a host is set up to run it.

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
