# Connect project tools

Only index material the host and its provider may receive. Start with
a disposable configuration.

1. [Build the Fern snapshot](LOCAL-INTEGRATIONS.md#build-and-inspect-a-snapshot).
2. [Register tools and test removal](LOCAL-INTEGRATIONS.md#try-registration-and-removal).
   Use the installed-copy instructions if you installed the full kit.
3. In the intended client, check that the three tools appear. Ask it to run
   star_search with the query "spreadsheets". Inspect the tool trace
   for D-17 and compare the hash to the input file.
4. To include excerpts before an assistant requests a tool, review the
   [Pi and Claude Code opt-in](AUTOMATIC-CONTEXT.md).
5. Detach before relocating the kit, revoking a source or deleting the index.

A descriptor records an intent to connect. A successful server probe confirms a
local handshake. Only a client trace can confirm that the host used the server.
See [troubleshooting](LLM-OPS-RUNBOOK.md) for missing tools or stale results.
