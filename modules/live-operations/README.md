# Live Operations

[Understand](../../docs/parts/live-operations/README.md#understand) · [Install](../../docs/parts/live-operations/README.md#install) · [Configure](../../docs/parts/live-operations/README.md#configure)

A foreground monitor for one local HTTP health endpoint. It reconnects for each check and keeps a small incident history even if you restart the monitor. No scheduled task, service manager, account login or messaging service is required.

<a href="../../docs/parts/figures/live-operations.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/live-operations-mobile.webp">
    <img src="../../docs/parts/figures/live-operations.webp" alt="A first failure schedules another check. A second failure raises one alert. A successful check closes the incident." width="100%">
  </picture>
</a>

## Start with the simulation

From the home screen of your file manager, open the extracted folder containing `modules`. On Windows, click the address bar, type `powershell` and press Enter. On Linux or macOS, open a terminal in that folder. Use Python 3.11 or later.

[PowerShell or bash]

    python -B modules/live-operations/monitor.py demo
    python -B modules/live-operations/monitor.py --self-test

The demo simulates a dropped connection, a timeout, an unavailable service and recovery. The self-test prints PASS without contacting a service.

## Watch an endpoint

First confirm that your service exposes a read-only HTTP health route on this computer. Choose one where success means a 2xx response and failure means a different status code. If it returns a login page or always reports 200 with details in the body, use a different health route. Only the response status is evaluated.

Create a private writable folder outside the checkout and any shared project. In the example it is called `my-monitor` beside the extracted folder. Replace 8000 and the route with the service's actual values. Use a separate new file per endpoint.

[PowerShell or bash]

    python -B modules/live-operations/monitor.py watch --port 8000 --path /health --state ../my-monitor/service.json

This runs in the foreground. The first result appears immediately after the check. Further output is limited to one local JSON line per alert or recovery. Keep this terminal open. To inspect the current state from a second terminal in the same folder, run the following command.

[PowerShell or bash]

    python -B modules/live-operations/monitor.py status --state ../my-monitor/service.json

| Result | What to do |
| --- | --- |
| UP | The latest check succeeded. Verify the actual job separately. |
| RETRYING | Wait for another check before intervening. |
| DOWN | Check the service and its logs. The monitor continues trying fresh connections. |
| STALE | The last reading is too old or the clock moved backwards. Check that the monitor is running. |

The status file retains the last 32 incident transitions and the latest result. Timestamps use Unix seconds. The deadline allows for the next delay, the timeout and two seconds of scheduling slack. Each snapshot replaces the previous one. A second writer cannot use the same state file. Reusing it for another port or route is refused.

## Adjust the checks

| Watch option | Default | Behavior |
| --- | --- | --- |
| `--path` | `/health` | Also accepts `/healthz`, `/ready` or `/readyz`. |
| `--interval` | 15 seconds | Normal delay after each check. Repeated failures double the delay. |
| `--cap` | 120 seconds | Maximum delay, at least the interval and at most 3600 seconds. |
| `--timeout` | 3 seconds | Total response deadline from 1 to 30 seconds. |
| `--threshold` | 2 failures | Consecutive failures required for one alert, from 1 to 100. |
| `--count` | 0 | Run continuously. For a one-time check use 1. |

A completed finite run or status read exits with 0 for UP and 1 for other readings. Invalid settings, state or writer conflicts return 2. Press Ctrl+C to stop continuous checks. This leaves the service running. A stopped monitor emits no alerts. Run status to detect an expired reading.

The monitor uses IPv4 loopback only, ignores proxies, follows no redirects, sends no credentials and discards response content. It never restarts a service, reconnects a chat session, resubmits a job or contacts an alert provider. Use trusted local storage. Stop the writer before removing its snapshot or lock file.
