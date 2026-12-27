# Performance Runtime

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Why start the same checker for every draft?

**What it is**

Performance Runtime keeps a local text checker ready while you compare proposed edits to one file. The first check starts a small Python process and loads your rules. The next draft can use the same process. A worker is just that process. It has no model account and cannot apply the proposed edit.

**How it upgrades your harness**

Imagine an assistant trying three versions of a release note. The first omits a required phrase. The second still includes an old warning. The third passes. Usually the assistant may have to start the checker three times. Here it can pay that startup cost once while keeping the same review rules. If someone edits the file in the meantime, the assistant has to review the new version before continuing.

<a href="../figures/performance-runtime.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/performance-runtime-mobile.webp">
    <img src="../figures/performance-runtime.webp" alt="Reuse a worker while the source and rules match. Stop for a new review when either input changes." width="100%">
  </picture>
</a>

### When is this worth using?

| Situation | Good choice |
| --- | --- |
| One occasional check | Use Verified Execution directly. There is little setup time to save. |
| Repeated checks on the same file under the same policy | Compare cold and warm timings on this machine. |
| A different user, project, file or set of rules | Close the session. Start a separate one for the new inputs. |
| A check hangs or you cancel | Stop the worker and discard the result. Decide whether to submit a new request. |

### Try a local measurement

From the repository home page choose **Code** then **Download ZIP**. Extract it. Open the folder containing `installer`. On Windows click the address bar, type `powershell` and press Enter. On Linux or macOS open a terminal there. Use Python 3.11 or later.

[PowerShell or bash]

    python -IB modules/performance-runtime/benchmark.py --samples 12

The test uses temporary files. It runs the same checks with a fresh process each time and with one process kept open. It also interrupts a worker and changes sample inputs to see how the checker responds.

## Install

Use [Execution Inspector](../execution-inspector/README.md#understand) to compare timings supplied by a host before and after changing how workers are reused.

Replace the example path with your project folder and preview the proposed instructions.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part performance-runtime

Review the preview. Add `--apply --yes` to install. This includes [Verified Execution](../verified-execution/README.md#understand). Reload your project instructions. The assistant can suggest reuse immediately in auto mode. For actual checks, use the [batch command or host connection](../../../modules/performance-runtime/README.md). Installation starts no background service.

## Configure

Use `auto` for relevant requests or `on` for standing guidance. In `watch` the assistant can report a match without running the checker. Use `off` to disable the guidance. Preview a change below and repeat with `--apply --yes`. Close any active session when disabling it.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part performance-runtime --mode off

## Check the result

Compare `cold.median_ms` with `warm.median_ms` for typical time. Look at `p95_ms` for slower checks and `startup_ms` for the first request. A smaller number is faster. Check `decisions_matched` before considering speed. The demonstration measures a small text check. Model response time, external providers and your production workload need their own measurements.

## Remove it

Close the session. Preview removal below and repeat with `--apply --yes`. A separately selected Verified Execution pack stays in place.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part performance-runtime --remove
