# MemoryWeaver

[All parts](../README.md) · Memory and knowledge · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Keep decisions and their evidence between sessions

**What it is**

MemoryWeaver is a local store for selected facts, decisions and references to the material behind them. It lets a connected assistant recover project history after a chat ends.

**How it upgrades your harness**

You can carry forward why a decision was made and check the original source before reusing it. This helps when different assistants revisit the same issue. The store needs records you choose to save and a client that can retrieve them.

<a href="../figures/memoryweaver.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/memoryweaver-mobile.webp">
    <img src="../figures/memoryweaver.webp" alt="Why did we choose CSV? A new chat can recover the reason behind an earlier decision. A saved reason helps the next agent explain the choice or revisit it." width="100%">
  </picture>
</a>

## Will the next chat remember why we chose CSV?

On Monday, you explain that a partner imports orders through a spreadsheet. On Friday, a new chat proposes switching to another format. The original decision is buried in a closed conversation.

**MemoryWeaver** stores selected project records on your machine so a connected assistant can find them again. A useful entry would look like this.

> **Fern-17 · Order exports**
>
> Keep CSV for the partner's order feed. Their spreadsheet imports it directly.
>
> **Source** — Partner acceptance notes, section 2.
>
> **Scope** — Order exports only. Internal reports can use other formats.

Ask a fresh session connected to the same store why the order feed uses CSV. Look for the reason, the source and the limit on where the decision applies. Then ask about internal reports. The assistant should leave that choice open.

You choose which material to save. The separate Memory Digest can surface recent entries at the start of a session.

### Two sessions editing one decision

On the computer that owns the store, one session can update a decision's room while a second session updates its tags. The portable SQLite adapter now reads and writes each metadata batch inside one transaction. Send only the fields that changed. Other fields survive. If one edit fails, the whole batch rolls back. Re-read the record after a lock error before trying again.

For two computers, keep the database on one local disk. Connect the other computer through an authenticated host service. Never let two machines open the database through a shared folder. Check the connection with a fictional decision, then retrieve it from the second session by its unique phrase. A list of available tools alone cannot prove the store can answer.

## Install

Follow the system README for a local installation. Choose a test data directory outside the kit. Add the Model Context Protocol (MCP) connection only if your client needs to call the store as a tool.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part memoryweaver

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py memoryweaver`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../memoryweaver.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../system/README.md)

## Configure

Choose a private data folder outside the kit. Define which decisions can be stored and how each record names its source. Test with a disposable record.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part memoryweaver --mode watch

## What connects

- **Data flow** — Scoped record → searchable summary and source reference.
- **Host requirements** — Python 3.11+. Use the MCP extra for a tool-server connection.
- **Optional companions** — [Memory Digest](../memory-digest/README.md)

## Check the result

Write a fictional decision in a test store and retrieve it by its unique name in another session.

## Research option

[Local vector snapshots](../../LOCAL-INTEGRATIONS.md#optional-vector-snapshots)
support exact search and IVF with optional e-means training. The default is off.
Selecting MemoryWeaver alone leaves the optional dependencies and index unconfigured.

## Remove it

Disconnect the store. Keep user records outside the package.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
