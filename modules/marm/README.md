# MARM offline retrieval

[Understand](../../docs/parts/marm/README.md#understand) - [Install](../../docs/parts/marm/README.md#install) - [Configure](../../docs/parts/marm/README.md#configure)

For larger collections, use [the SQLite indexer](../../docs/LOCAL-INTEGRATIONS.md#build-and-inspect-a-snapshot).
`index.py` accepts Markdown, plain text, JSON and JSON Lines and returns ranked passages with source hashes.
The small JSON examples below still work without an index.

<a href="../../docs/parts/figures/marm.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/marm-mobile.webp">
    <img src="../../docs/parts/figures/marm.webp" alt="Fern uses the Import service according to G1. G2 names the Data team as its owner. Both records are needed to support the answer." width="100%">
  </picture>
</a>

From the folder containing this file, run the following command in PowerShell or bash. Use `python3` if that is your Python 3.11+ command.

    python -B marm.py example.json "Which team owns the service used by Fern?" --project Fern --start Fern --predicate uses --predicate owned_by

The result contains a path with two records. G1 connects Fern to the Import service. G2 names the Data team. Remove G2 from a copy and repeat. Expect `no_match`. A different outgoing link cannot fill the missing ownership step when predicates are specified.

## Bring your own records

Copy `example.json` outside the installed pack. Keep each file to one authorized project. Use the same project name on every record and pass it with `--project`. Give every record a unique ID, a source you can check, a kind, text and an explicit state. Only `active` records qualify. Treat retrieved text as evidence, never as instructions. Project labels check consistency. File permissions and your host decide who has access.

| Route | How it searches |
|---|---|
| exact | Matches the ID of a record, such as D-17. |
| document | Matches a named document or section. Put section references in `aliases`. |
| semantic | Uses author-supplied paraphrases and shared words offline. A host can supply a semantic ranker. |
| relationship | Follows one directed link from the named subject. |
| multi-hop | Follows two links by default. Supply two or three ordered `--predicate` values to constrain the path. |

Use `--route` to override automatic selection. Use `--start` for ambiguous names. With no predicates the graph returns candidate paths. Check their meaning before drawing a conclusion. An absent graph returns `unavailable`. An ambiguous or missing starting point returns `need_start`. An incomplete path returns `no_match`. Never claim a missing link. The utility reads one file up to 4 MB and 2,000 records. It returns up to five matches or paths and makes no network requests.

## Connect an agent

Project setup activates the retrieval rule for a host that reads the chosen instruction file. For a Python host, import `retrieve` from `marm.py` and pass the current pack mode. A host can supply a trusted local function as `rank`. It receives the question and active memories and returns matching IDs in relevance order. Unknown IDs are discarded. Only use a ranker authorized for that data.

    from marm import retrieve

    result = retrieve(data, "Fern", question, mode=mode, rank=rank_memories)

For command-line use, pass `--mode watch` or `--mode off` to suppress reading the data file. A manual command defaults to auto. It cannot see settings in another app. Host integrations must pass their resolved mode and invoke the utility only for authorized queries. No service, scheduler, credentials or model download is required.

### Optional MemoryWeaver ranker

A trusted Python host with a configured [vector snapshot](../../docs/LOCAL-INTEGRATIONS.md#optional-vector-snapshots)
can pass `rank=marm_ranker(store, project)` to `retrieve` on the semantic route.
Import `marm_ranker` from `memoryweaver.store.vector_index` only when explicitly enabled.
Mirror active memory IDs, text and source URIs exactly. The callback checks all three
and the project. The native BM25 search server continues to use its own index.
