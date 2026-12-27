# Performance Runtime

[Understand](../../docs/parts/performance-runtime/README.md#understand) · [Install](../../docs/parts/performance-runtime/README.md#install) · [Configure](../../docs/parts/performance-runtime/README.md#configure)

The worker accepts complete file drafts with structured checks as well as
the replacement requests below. Follow the [complete draft format](../verified-execution/README.md#verify-a-complete-file).
Retries must keep the same source, digest and request format.

A foreground supervisor reuses the existing Verified Execution process for a bounded series of read-only checks. The portable pack includes that dependency. Run the following from the extracted folder containing `modules`.

[PowerShell or bash]

    python -IB modules/performance-runtime/runtime.py --self-test
    python -IB modules/performance-runtime/benchmark.py --samples 12

<a href="../../docs/parts/figures/performance-runtime.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/performance-runtime-mobile.webp">
    <img src="../../docs/parts/figures/performance-runtime.webp" alt="Reuse a worker while the source and rules match. Stop for a new review when either input changes." width="100%">
  </picture>
</a>

## Run a batch

Use the project, trusted policy and request format from the [Verified Execution guide](../verified-execution/README.md). Keep the policy outside the project and choose one regular, unlinked top-level source file. Each request is a JSON object with `file`, `sha256`, `before` and `after`. Supply the digest of the current source bytes. For a first test, follow that guide to create the trial folder and change.json. Save rules.json beside the trial folder, outside it. Pass the same request twice.

[PowerShell or bash]

    python -IB modules/performance-runtime/runtime.py --project ../trial --policy ../rules.json --requests ../trial/change.json ../trial/change.json

Expect one JSON line per completed request. Matching valid drafts share a review ID. The first process reports generation 1 and jobs 1 and 2. A rejected draft has no review ID. Exit 0 means all verified, 1 means at least one rejection, 2 means the batch stopped or did no work. Interrupting a batch closes the session. Never treat a review ID as write permission.

## Connect a host

Run the trusted module in a dedicated host process. With the runtime folder on its trusted Python import path, a host can keep a session open across requests. Load the project and account settings for both packs first. Only use this example for enabled, relevant work.

```python
from runtime import Session
from threading import Event

cancel = Event()  # Another host thread can call cancel.set().
with Session(project, trusted_policy, jobs=32, idle=30, timeout=5) as session:
    for draft in approved_drafts:
        result = session.check([draft], cancel=cancel)
        if result["status"] != "verified":
            break
        show_for_review(result["id"])
```

- Keep each session private to one user, project, policy and file revision. Never pool sessions across clients. Close on permission or mode changes, account switch or host shutdown. An explicit command uses its own `--mode` and does not read installer settings.
- Each request may contain one to three alternatives for the same replacement. A job handles one request at a time. A second concurrent submission returns `busy`. The CLI accepts up to 256 request files. A request line, policy or source can occupy up to 256 KiB each.
- Use `--jobs 1` for fresh processes. The default is 32 jobs per process, maximum 256. The host API closes an idle worker after 30 seconds by default, maximum 300. The next request can start a fresh generation.
- The default dispatch deadline is 5 seconds, maximum 60. Override it with `--timeout`. Cancellation and timeout discard the result and stop the child. OS process startup and cleanup can take additional time. An interrupted check is never resubmitted automatically.
- A changed source or policy closes the session with `stale`. Re-read the inputs and obtain a fresh review. A dead worker can be replaced on the next explicit check. Treat unavailable, blocked and unknown results as failures.

## Production checklist

The local benchmark alternates valid and invalid drafts on disposable files. It times dispatch through result delivery, including startup and shutdown for single-use workers. Warm samples exclude the first launch. It compares decisions and review IDs, simulates incomplete input, tests cancellation, deadlines, restart, isolation, byte limits and idle expiry. A mismatch stops the run.

Run representative traffic under the intended account and host limits. Measure memory, CPU, concurrent sessions, cleanup after host failure and latency under load. Enforce process isolation and hard memory or CPU ceilings in the host. These checks assume a stable trusted filesystem and do not provide an OS sandbox. Record the exact environment and review results before enabling long-lived service use. The sample always reports `production_qualified` as false.
