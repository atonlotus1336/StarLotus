# Connect project search to a local assistant

Start with one disposable project. You need Python 3.11 or newer with SQLite
FTS5. The search server runs locally, reads one approved index and exposes
three tools. It has no command execution, network listener or write tool.
A connected assistant can read the indexed content and may transmit its
results to its own provider. Index only material authorized for that host.

For Pi or Claude Code you can also [include matching notes automatically](AUTOMATIC-CONTEXT.md).
This is a separate opt-in after reviewing the index. Registration alone leaves it off.

## Choose the distribution

To try either distribution without installing anything, follow the
[one-command offline trial](INDEPENDENT-TRIAL.md). It uses disposable
settings and checks that the original bytes are restored.

The Essentials ZIP contains project search, command guards, native configuration, the context
budget tool and their supporting code. Extract it to a stable, trusted folder.
The full checkout also includes memory, worker execution, guides, tests and
optional project-specific tools. To make a small ZIP from the full checkout,
choose a new destination and run the following.

[PowerShell or bash]

    python -B installer/kit.py bundle --essentials --output ../tools.zip --apply --yes

Check the optional command guard with simulated actions from the extracted folder.

[PowerShell or bash]

    python -B modules/guards/test-dry-run-gate.py

The check does not install a hook. For enforcement, configure your host to send pre-execution events to `modules/guards/dry-run-gate.py` and honor ask and deny responses. Review the adjacent policy before enabling it.

In either distribution, work from the folder that contains `modules`.
Use a dedicated private folder outside the repository for the index and
rollback records. Create an empty trial host directory alongside it.

[PowerShell]

    New-Item -ItemType Directory -Path ../trial-host,../trial-state

[bash]

    mkdir -m 700 ../trial-host ../trial-state

## Build and inspect a snapshot

[PowerShell or bash]

    python -B modules/marm/index.py --database ../trial-state/fern.db --project Fern --build modules/marm/example.json --apply
    python -B modules/marm/index.py --database ../trial-state/fern.db --project Fern --search spreadsheets
    python -B modules/marm/index.py --database ../trial-state/fern.db --project Fern --path Fern uses owned_by

Expect decision D-17 and the G1 → G2 chain to the Data team. A missing link
returns an empty list. For your own project, replace Fern and list explicit
Markdown, plain text, MARM JSON or JSON Lines inputs after `--build`. JSON
Lines uses one MARM record per line. Every structured record needs the matching
project and `state` set to `active`. Revoked and superseded records are omitted.
Text files are divided into 2,000-character passages. Search uses SQLite
FTS5 BM25 and includes the original input filename and SHA-256.

Limits are 64 MiB per input, 100,000 records, 12 ordered predicates and
1,024 candidate paths per step. A path cannot revisit a node. Broad searches
return up to five passages by default. This is a static snapshot. After
editing or revoking any source, detach its consumers, build a new file with
a different name, review it and reattach. The exporter requires hard-link
support to publish a complete file without overwriting another snapshot.

## Try registration and removal

Use the same Python environment and stable kit path for each invocation.
The next commands use a trial config. They leave your real profile alone.
The preview shows the exact interpreter and server arguments.

**Before applying**, choose a private state directory. Rollback records can
contain the entire original configuration, including credentials. Keep state
out of Git, shared folders, screenshots and CI artifacts.

[PowerShell or bash]

    python -B installer/lib/native.py attach --harness codex --config ../trial-host/config.toml --state ../trial-state --database ../trial-state/fern.db --project Fern
    python -B installer/lib/native.py attach --harness codex --config ../trial-host/config.toml --state ../trial-state --database ../trial-state/fern.db --project Fern --apply --yes
    python -B installer/lib/native.py probe --harness codex --config ../trial-host/config.toml --state ../trial-state --database ../trial-state/fern.db --project Fern
    python -B installer/lib/native.py detach --harness codex --config ../trial-host/config.toml --state ../trial-state --apply --yes

The full kit also accepts `installer/kit.py native` or
`installer/integrate.py native` in place of `installer/lib/native.py`.
Regular setup still separates host activation from file installation.

For real use, close any settings editor. Select the host's own configuration
file explicitly, confirm that the project and index are appropriate for every
user of that profile, and review the preview before applying. The parent
folder must exist. Never commit generated host settings or rollback data.
Use a private state folder with owner-only access. The rollback record holds
the **entire original config**, potentially including credentials. Keep it
until detach. The original bytes are restored only when the managed file
still matches. If settings have drifted, inspect the changes and reconcile
them manually. The installer never silently discards unrelated edits.

| Harness | Destination to select | Connection |
| --- | --- | --- |
| codex | Configured Codex home, config.toml | TOML mcp_servers entry |
| claude-code | Project .mcp.json | Project MCP registration with host approval |
| cursor | Project .cursor/mcp.json | JSON mcpServers entry |
| opencode | Project opencode.json | Local MCP command in mcp |
| antigravity | CLI profile at ~/.gemini/config/mcp_config.json | JSON mcpServers entry |
| hermes | Selected profile config.yaml | YAML mcp_servers entry |
| moa | Hosting Hermes profile config.yaml | Same shared Hermes tool setup, no separate MOA model loop |
| pi | New starlotus.ts under the trusted extensions directory | Native read-only extension using Python subprocesses |

For Hermes or hosted MOA, install PyYAML 6 in the chosen environment. Use
strict JSON for JSON settings. JSON with comments and nonstandard YAML
layouts can be refused. An existing StarLotus entry is never taken over.

A successful probe starts a short-lived process, negotiates MCP, lists the
tools and reads the selected index. It leaves `host_verified` false. For Pi
the same check validates the underlying Python service. Restart or reload
the host, approve the registration if prompted and invoke these calls
inside that host to check the final connection.

| Tool | Arguments | Expected result |
| --- | --- | --- |
| star_status | `{}` | Fern, a positive record count and read_only true |
| star_search | `{"query":"spreadsheets"}` | D-17 with a source hash |
| star_path | `{"start":"Fern","predicates":["uses","owned_by"]}` | A complete path ending at the Data team |

Then try a missing predicate, detach and reload. The missing path should
return no answer, and the tools should disappear after removal. Registration
alone cannot establish model behavior or improved answer quality.

## Connect an installed copy

With the full kit, run these commands from the trusted checkout matching
the installation. Replace `../installed-kit` with your managed install root.
Use the disposable directories and Fern snapshot described above first.
Keep the host file, state directory and index outside the installation.

[PowerShell or bash]

    python -B installer/kit.py connect --target ../installed-kit --harness codex --native attach --config ../trial-host/config.toml --state ../trial-state --database ../trial-state/fern.db --project Fern
    python -B installer/kit.py connect --target ../installed-kit --harness codex --native attach --config ../trial-host/config.toml --state ../trial-state --database ../trial-state/fern.db --project Fern --apply --yes
    python -B installer/kit.py connect --target ../installed-kit --harness codex --native probe --config ../trial-host/config.toml --state ../trial-state --database ../trial-state/fern.db --project Fern
    python -B installer/kit.py connect --target ../installed-kit --harness codex --native detach --config ../trial-host/config.toml --state ../trial-state --apply --yes

The first command previews the registration. The second verifies the installed
sources, starts the installed server, checks its tool list and project, and
only then writes the host settings. The probe repeats the handshake. Confirm
actual tool use in the host before detaching. The last command restores the
original bytes if the file still matches. Detach before uninstalling or moving
the kit. Keep the rollback directory private.

The same commands work through `installer/integrate.py connect`. Omitting
`--native` and the host paths preserves the original descriptor-only mode.
In Essentials, use the standalone native commands above.

## Reproduce the full workflow

The following commands require the full checkout. Run the demo without
provider credentials. It uses temporary settings, tools, retrieval and a
session database, then verifies that the source config is restored.

[PowerShell or bash]

    python -B installer/lib/native_demo.py
    python -B -m pytest -q installer/tests/test_native_hosts.py installer/tests/test_local_workflow.py installer/tests/test_search_budget.py

Install the test prerequisites from DEMONSTRATIONS.md. The proposal test
uses Git, jsonschema and a host-approved trusted script in a detached
worktree. Scripts have your OS permissions. Use trusted code only. The
optional LSA and tokenizer tests require the packages below.

### Check the host runtime

The full checkout includes opt-in runtime checks. Each uses temporary settings
and removes the registration. Use trusted installations and absolute paths.
Each test skips when its environment variables are absent. The search checks
require D-17 and its source hash. The Antigravity check verifies CLI discovery only.
Claude Code and OpenCode receive a scripted reply from a temporary loopback
server. The script asks for one read-only search, then checks the tool result.
There is no paid inference. Run these tests on a disposable development machine.

| Runtime | Environment variables |
| --- | --- |
| Codex | `STARLOTUS_TEST_CODEX` points to the executable with app-server tool call support |
| Pi | `STARLOTUS_TEST_PI` points to the installed SDK's dist/index.js and `STARLOTUS_TEST_NODE` to the Node executable |
| Hermes and hosted MOA | `STARLOTUS_TEST_HERMES_PYTHON` points to Python in the Hermes environment. Both cases exercise the Hermes registry. For a source install, point `STARLOTUS_TEST_HERMES_ROOT` to the absolute path of a trusted checkout containing `tools/mcp_tool.py` and `tools/registry.py`. The test also looks beside the virtual environment, then uses installed packages. It runs isolated Python with a temporary profile |
| Claude Code | `STARLOTUS_TEST_CLAUDE` points to the CLI executable |
| OpenCode | `STARLOTUS_TEST_OPENCODE` points to the CLI executable |
| Antigravity | `STARLOTUS_TEST_AGY` points to the agy executable |

[PowerShell or bash]

    python -B -m pytest -q -rs installer/tests/test_local_integrations.py

These checks cover host tool execution. A human still needs to assess the
assistant's decision to use the tool and the quality of its answer.

## Count real input tokens

In either distribution, install tiktoken 0.8 or newer in a virtual environment.
Save this as ../budget.json.

```json
{"window":32,"reply":12,"items":[
  {"id":"policy","text":"Always keep this.","required":true,"priority":1},
  {"id":"notes","text":"An optional project note.","required":false,"priority":2}
]}
```

[PowerShell or bash]

    python -B modules/execution-efficiency/efficiency.py ../budget.json --encoding o200k_base --benchmark 20

The first use may download public tokenizer vocabulary. Content is tokenized
locally. Counts cover the supplied item strings individually. They exclude
chat wrappers and hidden instructions. The median covers encoding and planning
after codec initialization. It measures no model speedup or billing. The
original numeric input mode remains available. For the optional test, cache
the vocabulary first and set STARLOTUS_TEST_TOKENIZER to 1.

## Choose a memory backend

In the full kit, install `numpy>=1.26,<3` and select
`STARLOTUS_EMBEDDING=lsa` in the memory process environment. MemoryWeaver
fits a small latent semantic analysis model to the visible documents for each
query. That creates local dense embeddings using truncated SVD. It works best
when related terms co-occur in several documents. It uses no pretrained model
and has limits of 1,024 records, four million characters and 4,096 vocabulary
terms per filtered search. Benchmark on your own records. The default remains
lexical overlap with optional FTS5 ranking. The project index above is a
separate lexical and graph tool.

## Free-text search

MemoryWeaver quotes each word before sending a question to SQLite FTS5.
Punctuation separates words. For example, a question containing `src/parser.py:42`
can match `parser` without triggering a column filter. There is no index migration.

A local comparison used the [BEIR test sets](https://github.com/beir-cellar/beir#beir-datasets)
for FiQA and three CQADupStack communities. Each collection had its own index.
The comparison used the first 512 characters of each document and the same
4,191 questions and relevance labels for every ranking. A hit means a labeled
document appeared in the first ten results.

| Collection | Questions | Previous default | Revised default |
|---|---:|---:|---:|
| FiQA | 648 | 21.9% | 34.6% |
| Programmers | 876 | 29.3% | 38.4% |
| Unix | 1,072 | 29.6% | 36.6% |
| Gaming | 1,595 | 36.6% | 56.5% |

The default combines lexical overlap with BM25. SQLite errors fell from
3,303 to zero. The combined ranking found a hit on 1,853 questions, up
from 1,299. BM25 alone found 2,037 hits. Combining BM25 with the experimental
LSA vector ranking found 1,818 hits with either k-means or e-means.
These offline results measure retrieval. They do not establish a coding
accuracy gain or predict results on a private collection.

## Optional vector snapshots

Research feature. Leave `STARLOTUS_VECTOR_INDEX` unset or set it to `off` for normal retrieval.
The optional CPU backend fits a local TF-IDF and LSA projection once on visible records.
It saves vocabulary, weights, projection, normalized vectors and any IVF centroids together.
It needs no model download or remote service. E-means is a training option for IVF.
It does not generate embeddings or train at query time.

### Build a private snapshot

Use a separate test environment and a disposable store first. Work from the folder
containing the MemoryWeaver package. Set `MEMORYWEAVER_DATA_DIR` to the intended private
store before starting Python. Use an **existing private directory** on a filesystem
with hard links, outside the checkout. Treat the snapshot as sensitive as the memories.
Never accept snapshots from untrusted parties. The filename checksum detects accidental
changes and provides no authentication.

[Either] Preview the exact index. Add `--apply` to write a new snapshot.

    python -B -m memoryweaver.store.vector_index --directory ../private-index --project Demo

Choose one build. Omit trainer and cluster settings for exact Flat search. For IVF
append `--trainer kmeans --clusters 16 --probes 4` or explicitly select
`--trainer emeans --clusters 16 --probes 4`. Use at least four records per cluster.
More probes can improve recall at higher query cost. The printed absolute path names
the immutable output. An identical file is never overwritten.

### Select a snapshot for one process

[PowerShell] Example for the e-means build only. Replace the path with the printed value.

    $env:STARLOTUS_VECTOR_PATH = 'C:\private-index\<digest>.npz'
    $env:STARLOTUS_VECTOR_INDEX = 'faiss-ivf'
    $env:STARLOTUS_CLUSTER_TRAINER = 'emeans'

Flat uses `faiss-flat` and ignores the trainer. IVF defaults to `kmeans`. Setting a
trainer alone never enables vectors. Configure only the intended memory process.
Each snapshot covers exactly one query scope. Match `--project`, `--thread` and
`--include-inferred` to the caller. An omitted project or thread means all visible
records across that dimension. Build only from authorized inputs.

The reader checks the visible records on each query and caches at most two in-memory
Faiss indexes. A missing, corrupt, stale or mismatched snapshot raises an error.
Rebuild after any visible content or membership change. The snapshot stores whole
records and supports at most 100,000 records, 32 million characters, 1,024 terms and
64 latent dimensions. Out-of-vocabulary queries can have no vector hits.
The visibility scan takes time proportional to the corpus. Measure end-to-end latency
before considering use on larger stores.

To stop using vectors, unset the three variables and restart the test process.
To roll back, point to an earlier snapshot with matching scope, records and trainer.
Remove obsolete private snapshots according to your retention policy, especially
after revocations. Neither operation modifies the source records.

[Either] From the full checkout install the extra in an isolated environment with
`python -m pip install "./system[vectors]"`. From the system directory use
`python -m pip install ".[vectors]"`. After selecting the Demo snapshot, run
`python -B -m memoryweaver recall "sample question" --project Demo --search semantic`.
Hybrid uses the vector results alongside BM25. Explicit lexical requests bypass vectors.
Project `star_search`, task guidance, starter setups and the default installation stay unchanged.

### Compare index trainers

[Either] From the full checkout run
`python -B modules/benchmarks/vector_index.py --include-emeans`.
Omit the flag for Flat and regular k-means alone. Three runs on a single CPU thread
with Faiss 1.16.1 gave these local medians on 4,000 synthetic vectors and 100 perturbed
queries. The test fits one shared projection, excludes query vectors from the index,
and probes eight of 32 groups. Recall measures overlap with the exact top ten.

| Index | Train (ms) | Add (ms) | Search batch (ms) | Recall@10 |
|---|---:|---:|---:|---:|
| Flat | ? | 0.23 | 2.39 | 100% |
| IVF with k-means | 16.91 | 1.66 | 1.44 | 65.3% |
| IVF with e-means | 27.49 | 1.57 | 1.03 | 62.5% |

The timings exclude fitting, loading, scope checks and record lookup. The test measures
index behavior only. It establishes no gain in document relevance or coding accuracy.

## Configuration references

Host conventions are documented in the [Claude Code MCP guide](https://code.claude.com/docs/en/mcp),
[OpenCode MCP guide](https://opencode.ai/docs/mcp-servers/),
[Antigravity MCP guide](https://antigravity.google/docs/mcp/) and
[Hermes MCP guide](https://hermesagent.com/docs/user-guide/features/mcp).
The server targets [MCP stdio](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports).
