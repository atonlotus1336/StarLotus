# Memory Digest

[All parts](../README.md) · Memory and knowledge · **Pack**

Give a new session a short summary of recent memory.

Use this if every session begins with the same broad memory search. The writer prepares a snapshot of recent records. The startup reader opens that small file and emits up to eight short entries. A stub is a pointer that helps the agent decide which record deserves a full lookup.

## Try it on a small example

**Before** — A new session loads long notes about several projects before it knows what you are working on.

**Try this** — Use a test store with a recent Fern-17 record. Prepare the snapshot, start a new test session and ask which decision is worth reopening. Then try a test session with no snapshot.

**Expected result** — The first session gets a short reference and can fetch the details when needed. The second starts quietly without a digest.

**Watch for this** — Compare the snapshot time with the last decision. If the digest is stale, check the writer and the store path before changing the retrieval query.

## How to use it

Select the digest pack to include MemoryWeaver. Point the writer and reader at the same test store. Connect the reader to a session-start event once and inspect the injected context.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py memory-digest`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../memory-digest.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Memory store guide](../../../system/README.md) · [Implementation](../../../hooks/memory-digest.py)

## What connects

- **Data flow** — Local snapshot → startup context.
- **Host requirements** — Session-start hook, Python and a configured snapshot path.
- **Included by the selector** — [MemoryWeaver](../memoryweaver/README.md)

## Check the result

Opening a session with no snapshot adds nothing. A known test snapshot appears once.

## Remove it

Unregister the hook and leave the store intact.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
