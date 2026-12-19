# Orca Workers

[All parts](../README.md) · Performance and scaling · **Full kit + host**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Run eligible independent coding tasks using a qualified execution provider.

Choose Orca when a qualified host can run a batch of independent coding jobs. The parent still selects the execution strategy and checks returned work. Orca supplies worker capacity inside an eligible route. It does not decide how much review the result needs.

## Try it on a small example

**Before** — The project lists a parallel worker provider. A user assumes two workers will run whenever a request mentions two files.

**Try this** — Give the test provider two independent jobs with distinct output paths. Record both job identities, their results and which parent collected them. Repeat with one capability unavailable.

**Expected result** — A working integration provides separate evidence for each job. An unqualified provider must remain unavailable for dispatch. Check the actual execution record before reporting parallel work.

**Watch for this** — An installed executable proves only that a file exists. Check capacity and the ability to return results from the same environment that will launch the jobs.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Read the provider guide in the full kit. Supply a compatible Orca runtime separately and qualify the host with disposable work. Leave other clients unchanged until each passes.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Provider guide](../../../modules/additive-parallel/docs/ORCA-EXECUTION-PROVIDER.md) · [Implementation](../../../modules/additive-parallel/prime_bridge/orca_execution.py)

## Configure

Identify eligible independent jobs and verify provider availability in the runtime that will dispatch them. Keep unsupported work on the parent.

## What connects

- **Data flow** — Admitted batch → per-worker changes and test evidence.
- **Host requirements** — Orca runtime, supported routing host and local qualification.
- **Required for full use** — [Adaptive Parallelism](../parallel/README.md)

## Check the result

Require a verified two-worker fixture and reject unqualified execution.

## Remove it

Drain workers and disable the local provider binding.

## Origin

StarLotus integration with an external Orca runtime. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
