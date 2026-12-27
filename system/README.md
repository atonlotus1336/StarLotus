# system — the memory engine and RAG front-door

**MemoryWeaver** · [Understand](../docs/parts/memoryweaver/README.md#understand) · [Install](../docs/parts/memoryweaver/README.md#install) · [Configure](../docs/parts/memoryweaver/README.md#configure)

<a href="../docs/parts/figures/memoryweaver.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../docs/parts/figures/memoryweaver-mobile.webp">
    <img src="../docs/parts/figures/memoryweaver.webp" alt="Why did we choose CSV? A new chat can recover the reason behind an earlier decision. A saved reason helps the next agent explain the choice or revisit it." width="100%">
  </picture>
</a>

Two local services expose project information through MCP.

- **`memoryweaver/` + `memoryweaver-mcp/`** — cross-session memory. Stores
  decisions and facts as they happen, recalls them by deterministic hybrid search
  (SQLite FTS plus portable token similarity, fused). Two-tier retrieval keeps it cheap: agents fetch tiny
  "stubs" first and pull full text only for the hits that matter. The default is
  lexical. [Optional local LSA embeddings](../docs/LOCAL-INTEGRATIONS.md#choose-a-memory-backend)
  use NumPy and the visible corpus. Your store starts **empty** and downloads no model.
- **`rag-orchestrator/`** — one query endpoint in front of all your knowledge
  backends, so agents ask a single tool instead of juggling five. Reports honest
  `degraded` status when a backend is down instead of pretending health.

## Install just this part

Follow the [portable memory setup and verification guide](../docs/REPLICATION-GUIDE.md).
It describes the Python package, optional extras, private data paths and client checks.
