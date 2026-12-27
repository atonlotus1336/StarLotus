# Execution Inspector

[Understand](../../docs/parts/execution-inspector/README.md#understand) · [Install](../../docs/parts/execution-inspector/README.md#install) · [Configure](../../docs/parts/execution-inspector/README.md#configure)

Use this read-only view of agent activity to compare a slow run with a second attempt. The module writes local measurements and an optional report. It cannot approve steps, retry work or read a conversation transcript.

[PowerShell or bash]

    python -IB modules/execution-inspector/inspector.py --self-test
    python -IB modules/execution-inspector/inspector.py --demo --output trial.html

<a href="../../docs/parts/figures/execution-inspector.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/execution-inspector-mobile.webp">
    <img src="../../docs/parts/figures/execution-inspector.webp" alt="A failed file read and retry add time to the first sample run. The revised run uses one model call." width="100%">
  </picture>
</a>

## Connect the SDK

Install the selection from the full checkout. Create the bridge with the existing manifest, adapter and core. Pass the enrolled project root explicitly. Use a unique profile name per local identity. The SDK must be from the same kit version as the installed selection.

```python
bridge = UniversalHarnessBridge(
    manifest=manifest, adapter=adapter, core=core,
    project=project_root, profile="default", inspector_limit=512,
)
result = bridge.dispatch(local_event)
```

The bridge records completed dispatches and failures after translation. Each SDK session ID groups events into a run. It measures the dispatch and records a fixed operation category. It does not inspect the message text or assume every request calls a model. Supplying no project leaves recording disconnected.

A host that talks directly to a provider should report each model call once, using the same run handle. Use the numbers for that call only. Omit unknown fields. For example, a connected host can forward these sample measurements.

```python
observer = bridge.inspector
if observer is not None:
    observer.record(session_id, "model", ms=850, tokens_in=320, tokens_out=100)
    observer.record(session_id, "tool", tool="read", outcome="error", ms=120)
    observer.record(session_id, "tool", tool="read", retry=True, ms=180)
```

Only forward tool events that bypass the bridge. Avoid double counting. A host that uses a standalone export can import `Inspector` directly from the trusted `inspector.py` file and call `Inspector(project_root, "codex", "default", keep=512)`. Use a trusted module search path. The demo works without an installation. Real collection requires a matching project receipt created by the full installer.

## Event contract

| Value | Accepted data |
| --- | --- |
| Harness | codex, claude-code, cursor, opencode, pi, hermes, antigravity, moa, generic or agents |
| Run | A stable string of 1–512 characters. The store keeps a salted digest. The report replaces it with a local number. |
| Kind | request, model, tool, route, review, lifecycle or other |
| Outcome | ok, error, denied or review |
| Tool | read, search, write or terminal. Other names become other. |
| Measurements | Nonnegative integer milliseconds and optional model input and output token counts. Retry is a boolean. |

Inspect `observer.last_status` for recorded, skipped, watch, off, unavailable or idle. An absent receipt or a removed selection stops collection. Missing storage, malformed settings or a locked database can drop events. Concurrent submissions to one busy recorder can return `busy` and skip that observation. Observer failure leaves the original bridge result or exception intact. When a project or account setting is restrictive, the quieter mode wins. A host change may require a project refresh.

## Storage and cleanup

The local account stores SQLite history below `~/.starlotus/inspector`. Each project, harness and profile maps to its own opaque directory. The writer uses SQLite write-ahead logging on local storage. A power failure may lose recent measurements. The SDK releases its writer at shutdown. Direct callers should call `observer.close()` before changing accounts or cleaning up. The host can set a limit from 1 to 4096. The next successful write trims older events. Run numbers are local to a snapshot. Reports omit run digests, profiles, source paths, arbitrary labels, arguments, prompts, replies and error text.

To clear one history, stop its host callbacks, inspect `observer.folder` for that selection and remove only that directory. Exported HTML files are separate. Use local account permissions to protect the data. The report needs JavaScript, works offline and refuses to replace an existing file.

## Limits

This is diagnostic telemetry. It is incomplete when events are unavailable or overlap. It cannot prove delivery, success of an external side effect or a cost saving. Compare the same task and verify both outputs. Installation alone does not instrument third-party applications.
