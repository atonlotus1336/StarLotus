# Prime + OMP

[All parts](../README.md) · Agent orchestration · **Contract only**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Coordinate a coding proposal while the host controls final changes.

Choose this contract when a coding worker should propose changes in a disposable workspace. Prime Agent coordinates the assignment. Oh My Pi (OMP) performs bounded work. In the reference design Hermes owns permissions, evidence, model selection and the final decision to apply the patch.

## Try it on a small example

**Before** — An agent delegates a change and assumes a successful worker message means the main project has been updated.

**Try this** — On paper, assign one sample file and one acceptance test. Have the worker return a two-file patch. Compare the proposed changes with the original scope before considering the test result.

**Expected result** — The host identifies the extra file and holds the proposal. A corrected patch can be checked against the original revision and tested before an authorized application.

**Watch for this** — A reachable worker and a completed job are different observations. Verify the proposed patch, its source revision and the result of the host check separately.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part prime-omp

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual component. You can also download just the files using the ZIP instructions below.

### How to use it

Preview the contract pack and read the boundary rules. Live use needs the named runtimes and a separately configured bridge. Start with a throwaway project and keep the authoritative copy untouched.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py prime-omp`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../prime-omp.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Execution levels](../execution-router/README.md) · [Technical guide](../../../modules/prime-omp/README.md)

## Configure

Define which files a proposal may touch and who reviews it. Keep the worker isolated from the final write. A live worker requires a separately connected bridge.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
