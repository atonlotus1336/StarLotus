# MemoryWeaver

[All parts](../README.md) · Memory and knowledge · **Pack**

Carry decisions and their sources across sessions in a local store.

Choose a persistent store when a project decision needs to survive a closed chat. Save a short record of the decision, its scope and where the evidence lives. A later session can retrieve that record by subject. A startup digest can point to it, but the store is where the record lives.

## Try it on a small example

**Before** — After a restart, the agent proposes a format the project already rejected.

**Try this** — Use a disposable store. Save a fictional decision called Fern-17 that says the export must open in a spreadsheet. Include a source note. Close the session, reopen the same store and look up Fern-17.

**Expected result** — The new session retrieves the project decision and can point you back to the note. It can explain why the format was chosen without relying on the previous chat.

**Watch for this** — Open an empty store and repeat. Finding the decision there would suggest that another source supplied the answer. Verify the data directory before saving private material.

## How to use it

Follow the system README for a local installation. Choose a test data directory outside the kit. Add the Model Context Protocol (MCP) connection only if your client needs to call the store as a tool.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py memoryweaver`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../memoryweaver.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../system/README.md)

## What connects

- **Data flow** — Scoped record → searchable summary and source reference.
- **Host requirements** — Python 3.11+. Use the MCP extra for a tool-server connection.
- **Optional companions** — [Memory Digest](../memory-digest/README.md)

## Check the result

Write a fictional decision in a test store and retrieve it by its unique name in another session.

## Remove it

Disconnect the store. Keep user records outside the package.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
