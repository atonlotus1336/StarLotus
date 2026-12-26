# Run MemoryWeaver on another machine

The portable store uses SQLite. It starts empty. A directory named chroma
and the older ChromaDBAdapter import remain for compatibility. The portable
package does not need a ChromaDB server or a downloaded language model.

## 1. Choose a scope

Work in a fresh Python 3.11+ virtual environment. Keep the private store,
full-text index and any spool files outside the repository. Do not transfer
a personal memory database, session log or host profile with the kit.

## 2. Install the local package

From the full kit root, install the core. The optional extras add NumPy for
local LSA or the MCP package for the separate tool server.

[PowerShell or bash]

    python -m pip install ./system

For both optional features use this command in the same environment.

[PowerShell or bash]

    python -m pip install "./system[lsa,mcp]"

## 3. Configure a fresh trial

Use a new private directory. Set these variables in a disposable terminal
before launching the process. Use the same variables in every process that
should share the trial data.

[PowerShell]

    $trial = New-Item -ItemType Directory -Path ../memory-trial -ErrorAction Stop
    $env:MEMORYWEAVER_DATA_DIR = $trial.FullName
    $env:MEMORYWEAVER_FTS_DB_PATH = Join-Path $trial.FullName 'fts.db'

[bash]

    mkdir -m 700 ../memory-trial && export MEMORYWEAVER_DATA_DIR="$(cd ../memory-trial && pwd)"
    export MEMORYWEAVER_FTS_DB_PATH="$MEMORYWEAVER_DATA_DIR/fts.db"

Stop if directory creation fails. Check the paths before continuing.
For an MCP connection, point your trusted host at the environment's Python
interpreter and the absolute path to system/memoryweaver-mcp/server.py.
Set MEMORYWEAVER_SOURCE_DIR to the absolute system folder from the same
checkout. Configure both data variables explicitly. The project search
registration in [local integrations](LOCAL-INTEGRATIONS.md) serves a separate
read-only snapshot. MemoryWeaver has additional tools that can change records.
Grant access only to trusted clients.

## 4. Verify the selected store

[PowerShell or bash]

    python -B -m memoryweaver status
    python -B -m memoryweaver sync-fts
    python -B -m memoryweaver recall sample --search lexical

Expect zero live records and an empty result on a new store. If you see
existing data, stop and inspect the configured paths. With pytest and the
optional dependencies installed, check writes, retrieval and isolation on
temporary records from the kit root.

[PowerShell or bash]

    python -B -m pytest -q -rs installer/tests/test_memory_roundtrip.py installer/tests/test_search_budget.py

Explicit semantic recall uses local LSA. It reports a missing numerical
dependency instead of returning word overlap under a vector label. Hybrid
recall defaults to BM25 and lexical ranking. See the [corpus limits](LOCAL-INTEGRATIONS.md#choose-a-memory-backend).
After registering a server, check memory_status and the active directory in
the client. A local test cannot establish that a client loaded its settings.

## 5. Disconnect

Stop the trial processes, remove the trial server entry and close the
disposable shell. Keep the private directory separate from all public
exports. Review any data before removing it.
