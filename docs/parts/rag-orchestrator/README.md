# RAG Orchestrator

[All parts](../README.md) · Memory and knowledge · **External service**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Ask several knowledge sources through one retrieval interface.

Retrieval-augmented generation (RAG) means looking up material to support an answer. An orchestrator gives the client one place to send a question to several search services. Each result needs an identifiable source and a clear indication of which services responded.

## Try it on a small example

**Before** — A document search succeeds, a memory search times out and the combined answer claims no decision exists.

**Try this** — Make two columns on paper for project records and product documentation. Put a CSV decision in the first and the export instructions in the second. Cover the first column and ask why CSV was chosen.

**Expected result** — A useful response identifies the missing records service. It can still cite the instructions for how to export. It leaves the original reason unresolved.

**Watch for this** — An empty result and a failed request have different meanings. Require a separate availability indicator for each source before relying on combined answers.

## Install

This component runs outside StarLotus. There is no standalone installer in this kit. Check [host requirements](#what-connects) before connecting your own service.

### How to use it

This public kit describes the integration boundary. It omits the gateway implementation. Use the retrieval playbook for a manual alternative, or connect a separately provided gateway to test sources first.

[Manual alternative](../retrieval-playbook/README.md)

## Configure

Choose authorized sources, set a timeout per source and decide how partial results are reported. Verify that an unavailable source is visible to the caller.

## What connects

- **Data flow** — Query and scope → results, citations and backend status.
- **Host requirements** — Compatible MCP client and configured retrieval backends.
- **Optional companions** — [MemoryWeaver](../memoryweaver/README.md)

## Check the result

Take a test backend offline. Results must identify the missing source.

## Remove it

Remove the gateway binding and retain access to the original backends.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
