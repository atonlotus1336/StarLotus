# Execution Inspector

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Why did the same job take longer this time?

**What it is**

Execution Inspector gives you a timeline of the steps your assistant took. Open a report in your browser to see where time went, which calls failed and how many tokens the model used when those counts are available. You can compare two runs without rereading either conversation.

**How it upgrades your harness**

A slow answer can have several causes. In the example below, the assistant had to read a file twice and ask the model a second time. You can identify the failed step, correct the input and repeat the task. Compare the new timeline and check the result itself before deciding whether the change helped.

<a href="../figures/execution-inspector.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/execution-inspector-mobile.webp">
    <img src="../figures/execution-inspector.webp" alt="A failed file read and retry add time to the first sample run. The revised run uses one model call." width="100%">
  </picture>
</a>

### Try the dashboard

From the repository home page choose **Code** then **Download ZIP**. Extract the folder and open the directory containing `modules`. On Windows click the address bar, type `powershell` and press Enter. On Linux or macOS open a terminal there. Use Python 3.11 or later.

[PowerShell or bash]

    python -IB modules/execution-inspector/inspector.py --demo --output example.html

Open **example.html**. Select **Errors & reviews** to isolate the failed read. Select **Retries** to find the next attempt. Switch the timeline to **Revised run** and choose **All events**. The example uses invented measurements. No account, live agent or internet connection is needed.

### What the numbers mean

| Display | How to use it |
| --- | --- |
| Recorded time | Compare the sum of reported durations. Parallel steps can overlap, so use a separate clock for total task time. |
| Tokens | Compare model input and output. A dash means unknown. A plus sign marks a partial total. |
| Errors and reviews | Inspect calls that failed or need attention. Check the outcome before retrying a write. |
| Retries | Hosts can flag a retry. A repeated category after a failed tool is only a possible retry. |
| Run number | Identifies a group within this report. The host chooses the session or task boundary. |

## Install

From the full checkout, replace the sample path with your project and choose its harness. Preview first.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness codex --part execution-inspector

Review the files, then repeat with `--apply --yes`. The default is `auto`. The project rules describe the feature. A connected [adapter bridge or host callback](../../../modules/execution-inspector/README.md) supplies the events. A client that only reads instructions can run the demo but cannot observe its own calls automatically.

## Configure

Choose `auto` to record requests, tool calls, model events, routes, reviews and errors. Choose `on` to include successful lifecycle and other operations too. Choose `watch` to check the connection without storing events or `off` to stop recording. Preview a mode change and repeat with `--apply --yes`.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part execution-inspector --mode watch

Return to `auto` before collecting data. Each project, harness and profile has its own history. By default the latest 512 events are kept. Older runs may be incomplete.

## Check the result

After connecting the host, run one task. Export from the same account and folder using a new output name each time.

[PowerShell or bash]

    python -IB modules/execution-inspector/inspector.py --project "../my-project" --harness codex --profile default --output report.html

Open **report.html** in your browser. It is a snapshot. If it is empty, check the project path, profile, host connection and mode. Missing model counts mean the host must supply usage. Keep reports private because timestamps and activity patterns can still reveal information.

## Remove it

Preview removal below, then repeat with `--apply --yes`. The recorder checks the project selection on each event. Existing private history and exported reports remain yours. See [storage and cleanup](../../../modules/execution-inspector/README.md) to remove them separately.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part execution-inspector --remove
