# RAG Orchestrator

[All parts](../README.md) · Memory and knowledge · **External service**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## “I found no decision” and “I couldn't search the decisions” mean different things

Suppose you ask, “How do we export orders, and why did we choose that format?” The handbook has the instructions. A separate memory store has the original decision.

A **RAG Orchestrator** lets an assistant ask several sources through one connection. RAG means *retrieval-augmented generation*. The assistant gathers material before writing its answer.

| Source | What came back |
|---|---|
| Handbook | Choose Export, then CSV. |
| Decision store | No response before the time limit. |

A careful answer gives you the export steps and says the reason remains unknown because the decision store was unavailable. You can retry that search later without repeating the handbook lookup.

This guide describes an external service. StarLotus includes the integration guidance. Running a combined search requires your own service, access to each source and a client that reports partial results.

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
