# Live Operations

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Can I still reach the service I checked earlier?

**What it is**

Live Operations is a small program that keeps checking one local service while you work. It asks the service for a health response, records the last result and tells you when the connection fails or returns.

**How it upgrades your harness**

An installation check tells you what worked at setup time. A running monitor lets you catch a later outage during a long task. It groups repeated failures into one incident. Your agent can read the latest status before suggesting a retry, even if you have closed the original chat.

<a href="../figures/live-operations.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/live-operations-mobile.webp">
    <img src="../figures/live-operations.webp" alt="A first failure schedules another check. A second failure raises one alert. A successful check closes the incident." width="100%">
  </picture>
</a>

### Try a failure safely

From the repository or extracted pack folder, open a terminal and run this simulation with Python 3.11 or later. It uses no network and writes no status file.

[PowerShell or bash]

    python -B modules/live-operations/monitor.py demo

Follow the five checks. The first passes. A dropped connection leads to `RETRYING`. A timeout opens an incident and prints `ALERT`. A further failure increases the wait without another alert. The final success prints `RECOVERED` and restores the usual interval.

**What the result means**

A successful response proves the health endpoint answered. A chat ticket, account login or queued job can still fail. Check that specific operation before assuming it worked. A stale reading means the monitor itself needs attention. Never replay an unfinished request based on this report alone.

## Install

From the GitHub front page, open **Code**, select **Download ZIP** and extract it. Open a terminal in the folder that contains `installer`. To preview adding only this pack to your project, replace the example project path below.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part live-operations

Review the selection and repeat with `--apply --yes` to save it. The project gains automatic guidance and an offline self-test. For an independent copy, use the pack exporter instead.

[PowerShell or bash]

    python -B installer/parts.py live-operations --output ../live-operations.zip --apply --yes

## Configure

Open [the monitor instructions](../../../modules/live-operations/README.md) to choose a local endpoint and a private status file. Start the monitor only for a service you control. Press Ctrl+C to stop it.

Project guidance defaults to `auto`. Use `--mode off` with the integration command to disable guidance, or `--mode watch` for observation only. Neither setting starts or stops a terminal process. [Compare modes](../../PACK-CONTROLS.md).

## Check the result

Run the demo. Expect one alert and one recovery. For a live check, use the status command and verify the timestamp.

## Remove it

Stop the monitor. Preview `--part live-operations --remove` on your project, then apply the reviewed change. Keep or remove the private snapshot and lock file separately.
