# Memory Digest

[All parts](../README.md) · Memory and knowledge · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Start a session with a short briefing

**What it is**

Memory Digest is a startup hook that prepares a compact selection of recent saved context for a new chat. MemoryWeaver holds the records. The digest decides what to put in front of the assistant at the start.

**How it upgrades your harness**

You spend less time repeating recent decisions and the model has more room for the current request. A digest is selective and can go stale. Check the source when a detail affects an important decision.

<a href="../figures/memory-digest.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/memory-digest-mobile.webp">
    <img src="../figures/memory-digest.webp" alt="What belongs in a new session? The startup hook looks for a recent summary of saved decisions. For a consequential decision, follow the pointer to the original evidence." width="100%">
  </picture>
</a>

## What should be waiting when a new chat opens?

A project may have hundreds of saved notes. Reading them all at the start of every conversation would use space you need for the task itself.

A **Memory Digest** gives a new session a short list of recent leads. For example, the first thing the assistant receives might be a single reminder.

> **Fern-17** — Order exports must open in the partner's spreadsheet. Reopen the partner acceptance notes for details.

If the next question concerns an order export, the assistant can look up Fern-17 in MemoryWeaver. If you're working on a logo, the order history can stay in storage.

### Why an empty session can be correct

The startup hook reads up to eight short entries from `recent-digest.json`. It needs access to that file. With automatic refresh off, only a later lookup needs the store. If no snapshot exists, the session starts without a digest. If the same entry appears twice, check whether two startup hooks are reading the same file. Removing the hook leaves your stored records in place.

## Install

Use the separate [Session Continuity pack](../session-continuity/README.md#understand) to move an unfinished task between assistants while preserving its limits and open questions.

Select the digest pack to include MemoryWeaver. With MemoryWeaver installed, set `MEMORYWEAVER_DATA_DIR` to your test store and refresh the snapshot.

[PowerShell or bash]

    python -m memoryweaver digest --n 8

Check that `recent-digest.json` appears in that folder. Set the same directory for `hooks/memory-digest.py` and connect it to session start. For automatic refresh at session end, configure the placeholder paths in a private copy of `hooks/memory-digest-write.sh`. Check the file timestamp after the session closes.

Included dependencies — [MemoryWeaver](../memoryweaver/README.md).

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part memory-digest

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py memory-digest`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../memory-digest.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Memory store guide](../../../system/README.md) · [Implementation](../../../hooks/memory-digest.py)

## Configure

Choose which recent records belong in the startup summary. Connect the reader at session start only after the store is available. Check for duplicate entries.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part memory-digest --mode watch

## What connects

- **Data flow** — Local snapshot → startup context.
- **Host requirements** — Session-start hook, Python and a configured snapshot path.
- **Included by the selector** — [MemoryWeaver](../memoryweaver/README.md)

## Refresh a stale snapshot at session start

By default the reader uses the saved snapshot. If your host sometimes misses
the session closing hook, set `STARLOTUS_DIGEST_REFRESH_SECONDS` to `3600` in
the environment of the session-start hook. It checks the file age when a
session opens. It does no work between sessions.

Set `MEMORYWEAVER_DATA_DIR` to the absolute path of an existing, initialized
store. Use the Python environment that runs MemoryWeaver. From the extracted
kit folder, try a single startup with an example store you control.

[PowerShell]

    $env:MEMORYWEAVER_DATA_DIR = (Resolve-Path ../my-store).Path
    $env:STARLOTUS_DIGEST_REFRESH_SECONDS = "3600"
    '{}' | python -B hooks/memory-digest.py

[bash]

    export MEMORYWEAVER_DATA_DIR="$PWD/../my-store"
    export STARLOTUS_DIGEST_REFRESH_SECONDS=3600
    echo '{}' | python3 -B hooks/memory-digest.py

A missing snapshot or one at least an hour old triggers a local refresh.
A second session reuses the result. If the store is unavailable, the lock is
busy or the refresh exceeds eight seconds, the session can start without
memory context. Refresh uses the same local store as the regular writer.

Choose a whole number of seconds from 60 to 999999999. Set the value to
`0` or remove it to return to reading only. No background task is installed.

## Check the result

With refresh disabled, opening a session with no snapshot adds nothing. A known test snapshot appears once.

## Remove it

Unregister the hook and leave the store intact.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
