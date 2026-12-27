# Prime + OMP

[All parts](../README.md) · Agent orchestration · **Contract only**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Separate coding assignments from permission to apply them

**What it is**

Prime + OMP is a contract between a coordinator and a coding worker. It describes the scope the worker receives and the proposed changes and evidence the coordinator should get back.

**How it upgrades your harness**

A parent harness can check whether a worker stayed within scope before accepting its work. Use this when delegating code changes to another runtime. The pack supplies the agreement and requires a separately configured worker.

<a href="../figures/prime-omp.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/prime-omp-mobile.webp">
    <img src="../figures/prime-omp.webp" alt="What if a patch touches an extra file? Only import.py was approved for this repair. Hold the patch. Ask for a narrower fix or explicit approval for the extra file." width="100%">
  </picture>
</a>

## A worker fixed the bug and changed a second file

You authorize a repair to `import.py`. The worker returns a patch that changes both `import.py` and `settings.py`. Every test passes. Do you accept the patch?

**Hold it for review.** The worker may have solved the problem by changing a setting that other people rely on. The test result tells you something about behavior. It cannot expand the assignment.

In this design, **Prime Agent** coordinates the assignment. **Oh My Pi (OMP)** works on a proposal in a separate workspace. **The host**, Hermes in the reference design, controls permissions and decides whether to apply the proposal.

Ask for a revised patch limited to the agreed file or review the larger scope first. The selectable pack describes this contract. Running a real worker requires a separate connection.

## Install

Use the separate [Execution Providers pack](../execution-providers/README.md#understand) to check readiness and test a host binding before handing it work.

Preview the contract pack and read the boundary rules. Live use needs the named runtimes and a separately configured bridge. Start with a throwaway project and keep the authoritative copy untouched.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part prime-omp

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py prime-omp`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../prime-omp.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Execution levels](../execution-router/README.md) · [Technical guide](../../../modules/prime-omp/README.md)

## Configure

Define which files a proposal may touch and who reviews it. Keep the worker isolated from the final write. A live worker requires a separately connected bridge.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part prime-omp --mode watch

## What connects

- **Data flow** — Scoped coding task → proposed changes and verification evidence.
- **Host requirements** — Hermes integration, Prime Agent, Oh My Pi and an authorized local bridge for live use.

## Check the result

Check the portable contract first. Use a disposable task to verify the host controls application.

## Remove it

Stop accepting new jobs, drain workers and disconnect the bridge.

## Origin

StarLotus bridge to Prime Agent and Oh My Pi. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
