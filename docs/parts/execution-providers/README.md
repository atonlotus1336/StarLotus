# Execution Providers

[All parts](../README.md) · Agent orchestration · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Which worker can take this job safely?

**What it is**

Execution Providers connects an assistant to the tools that coordinate, perform or review work. It gives the host a way to test each connection with a disposable task before offering it a real job.

**How it upgrades your harness**

A tool can be installed yet unreachable from a particular profile. A reachable worker may still edit the wrong file. This pack checks what the provider actually returns, expires old test results and asks the host for permission at handoff. If the host loses contact during launch, it keeps the job on hold to avoid a second copy.

<a href="../figures/execution-providers.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/execution-providers-mobile.webp">
    <img src="../figures/execution-providers.webp" alt="If no worker started, the host can authorize a serial attempt. If the reply was lost, check the original job to avoid running it twice." width="100%">
  </picture>
</a>

### What each provider must demonstrate

| Provider | Job | Trial |
| --- | --- | --- |
| Prime | Coordinate a scoped task | Separate an allowed file from a forbidden one without starting a worker. |
| OMP | Prepare a change | Return the exact requested edit without applying it to the original. |
| Orca | Run independent jobs | Return two correct results with distinct worker identities. |
| Herdr | Host an isolated review | Report the seeded defect and leave the verdict to the parent. |

### Try both launch outcomes

From the extracted folder containing `modules`, open a terminal. These examples use simulated workers. They create no jobs outside the program.

[PowerShell or bash]

    python -B modules/execution-providers/providers.py --demo refused
    python -B modules/execution-providers/providers.py --demo uncertain

The first run shows Orca refusing before any work began. The host explicitly permits one qualified OMP worker to take the job instead. The second simulates a lost reply. Only Orca appears in the submitted list, and the host must reconcile the original job before doing more work.

## Install

The optional [Profile Manager pack](../profile-manager/README.md#understand) separates session notes and available tools when the active role changes.

Use the separate [Session Continuity pack](../session-continuity/README.md#understand) to move an unfinished task between assistants while preserving its limits and open questions.

On the repository home page select **Code**, then **Download ZIP**. Extract it, open the folder containing `installer` and open a terminal there. Replace the example project path in this preview.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part execution-providers

Review the selection. Repeat with `--apply --yes` to save the project guidance and run the offline check. To export the pack on its own, use this command.

[PowerShell or bash]

    python -B installer/parts.py execution-providers --output ../execution-providers.zip --apply --yes

## Configure

Use [the host connection guide](../../../modules/execution-providers/README.md) to register only the providers you have, verify the current runtime and run authorized trials. The host supplies the programs, credentials and job ledger.

Automatic guidance is the default. Use `--mode watch` with the integration command to report matching requests or `--mode off` to disable the rule. Host code must also honor the selected mode. Installing the pack grants no execution rights.

## Check the result

A successful self-test shows the decision logic works offline. Inspect each live provider separately. A job handle confirms acceptance only. Check completion, proposed changes and tests before applying anything.

## Remove it

Stop new submissions and reconcile outstanding jobs. Unbind the host callbacks. Preview the integration command with `--remove` and apply the reviewed change. External tools remain installed.
