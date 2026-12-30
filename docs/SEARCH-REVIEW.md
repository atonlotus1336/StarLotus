# Search, command review and host checks

## Finding the right guide

The [100 questions](../modules/benchmarks/document_queries.json) cover 20 project guides. Each question has one intended guide. Some answers also appear elsewhere. The development team wrote the questions after designing the changes. This measures retrieval on familiar documentation. It cannot establish performance on unseen projects or how often an assistant completes a repair.

[Either] Run `python -I -B -S modules/benchmarks/document_queries.py --details` from the checkout. On the 20 guides, the intended guide ranked first **87/100** times with revised search and **73/100** with earlier search. Top three counts were 97 and 91. Mean reciprocal ranks through ten were 0.9228 and 0.8237. Both arms used the same updated files. The removal question still reached first place.

Twenty questions gained first place. Six lost it, covering memory retention, Pi context, ordinary sessions, invalid answers, the Qwen3 trial and procedure selection. Of 499 passages, 370 exceeded 800 characters. Compact search preserved all 100 top-five lists. Combined input SHA-256 was `40a273e8f5113f642f1fc853cb961ccaa11fda7c77670e7c38a68cc08b2dbe07`.

The earlier corpus at commit `dc94dea` gave 86 versus 71. We used the familiar questions to spot missing migration guidance while editing these documents. This is a development check.

### More sources in the same index

The mixed index adds code, links and other documents. We held the 100 questions and their expected guides fixed. The first two rows isolate the change in indexed material using the same reader. The last row changes only the reader.

| Snapshot | Reader | First | Top three | MRR at 10 |
| --- | --- | ---: | ---: | ---: |
| 399 records | 50ff9a5 | 86 | 92 | 0.9045 |
| 482 records | 50ff9a5 | 86 | 90 | 0.9001 |
| Same 482 records | Revised | 87 | 95 | 0.9119 |

The ordinary-session guide fell from first to fifth behind newer instructions and code. A second passage from the same workflow displaced the graded-patch guide from third to fourth. Both now rank third. An expected guide is only one possible answer. We examined these questions during development, so this is a regression check on familiar data.

When a heading matches one query term exactly, another term can match a simple English ending such as “session” in “sessions”. The reader also checks for repeated Markdown sources in the first three hits. A different guide can move ahead of a repeat if it scores within the weight of one primary term. Stronger repeats remain in place. No passage is removed. Single-term lookups and JSON-only indexes keep their previous ordering.

[Either] To check a private snapshot containing the 20 labeled guides, use its exact project name. The output contains aggregate scores. Add `--details` for public questions, expected guides and ranks. This command opens the existing database read-only. The mixed snapshots are local and the public guide-only run uses different inputs.

    python -I -B -S modules/benchmarks/document_queries.py --snapshot "../knowledge.sqlite" --project "StarLotus"

### Ordinary coding evidence

[Either] Point the [audit](../modules/benchmarks/session_evidence.py) at the existing diary and the corresponding reader counter directory. Follow the [opt-in procedure](REPOSITORY-STUDY.md#ordinary-sessions) for real work.

    python -I -B -S modules/benchmarks/session_evidence.py "../sessions.db" audit "../usage"

Each host has separate counts for enrolled and closed ordinary sessions with normal search available. Linked sessions have a measured call between enrollment and completion. A hit and a reported change in the same session cannot establish causation. Raw and unlinked calls appear separately. Never count anonymous activity, test runs or benchmark responses as ordinary sessions.

### Historical guide corpus

The following table and passage measurements use the earlier guide text. The coding guide itself is part of the corpus, so changing instructions can affect both rankings.

| Measure | Earlier search | Revised search |
| --- | ---: | ---: |
| Intended guide at rank one | 75/100 | 87/100 |
| Intended guide in the first three passages | 90/100 | 93/100 |
| Mean reciprocal rank through ten | 0.8374 | 0.9122 |

Seventeen questions gained a first-place hit and five lost one. The losses concern memory retention, automatic Pi context, retry criteria, reproducing the guidance trial and selecting a procedure. The two original test environments agreed on each ranking. The combined input SHA-256 was `b5a3ab38784383d0c5118f0739a43fa316529d4fc0652812e509e0ad88a7f592`.

The [runner](../modules/benchmarks/document_queries.py) uses identical source bytes for both arms. It reproduces the 2,000-character windows, OR query and FTS5 ranking of `7739b3b`. It scores the first passage from the intended file, with zero for a miss in ten. For “How do I undo an installation?” the removal guide moved from outside ten to first. On the smaller architecture, quick start and removal example it moved from ninth to first.

**Build a fresh snapshot from the original files** to get new boundaries. Use a new output path and verify citations before switching the host. Existing snapshots retain their stored text. Migration copies existing rows and only chunks newly supplied sources. Plain JSON record collections keep their BM25 path. The historical code benchmark again located a changed file in the first three for 107 of 120 changes, versus 91 for keyword search. [Study limits](BLIND-REPAIRS.md#extension-with-120-additional-changes)

The file reader prefers headings and simple top-level definition patterns. Long sections still split at paragraph, line or word boundaries. A single token longer than the limit can split. The reader uses simple heuristics. Offsets count decoded characters. When a matching excerpt starts later, `excerpt_offset` gives its position and `offset` still identifies the passage. The query uses a small English vocabulary and reranks up to 100 candidates by terms, headings, phrases and initial rank.

## Complete passages

Search now returns the complete indexed passage for each file hit, up to 2,000 characters. For the installation question, search and automatic context returned all 1,330 characters of the removal guide, including the uninstall instructions. Longer documents can span multiple passages. JSON records retain bounded previews. The behavior selector still rejects potentially incomplete examples.

Automatic context first selects focused matches and related citations. It then expands file passages within the remaining space. The 4,096-byte limit counts the UTF-8 evidence array, including citation metadata. Check the source if the relevant section falls outside that budget.

| Measure over the same 100 questions | 20 public guides | Mixed snapshot with 399 records |
| --- | ---: | ---: |
| Intended guide first | 87 | 86 |
| Intended guide in the first three | 93 | 92 |
| Search hits longer than 800 characters | 376 of 499 | 370 of 500 |
| Questions with unchanged top-five order | 100 | 100 |
| Automatic context citations | 143 | 148 |

Each query contributed up to five search hits. The order check compares full passages with the same ranker's focused previews. The earlier 75-to-87 gain came from the search changes described above. Returning more text did not improve rank. These results do not measure repair success.

[PowerShell or bash] Run the same checks on the current public corpus. The table above records the historical corpus.

    python -B modules/benchmarks/document_queries.py --details
    python -B -m pytest -q installer/tests/test_search_quality.py installer/tests/test_reader_refresh.py

The runner checks source hashes, character offsets, complete passages and context byte counts. The second column summarizes a separate local check that also included code and relationship records. All 166 indexed file passages matched the source text. The mixed snapshot is outside the public fixture. Only aggregate counts are included.

## Reader updates

A server running older code needs one MCP reconnect to load this adapter. After that, the managed stdio server keeps the connection open during compatible in-place kit upgrades. On each call it checks the installed reader files against the local installer manifest and runs the reader in a fresh Python process. This adds process startup time. The installation directory and manifest must be trusted. The checks can detect a partial update but cannot authenticate a publisher.

Two disposable MCP connections picked up a reader change and rollback. Both refused a mismatched file, a missing manifest and a database for another project. The [connection test](../installer/tests/test_reader_refresh.py) uses no model or live profile. The project, database path and enabled tools remain fixed for the connection. Reconnect after changing those settings or the tool schema. Source checkouts without an installer manifest retain the ordinary in-process reader.

## Command review

The [hook probes](../installer/tests/test_guard_inputs.py) use JSON input only. Forced Git refspecs, discarding checkout paths, file truncation, variable-selected commands and pipelines into a shell now request review. The hook never decodes or executes a submitted payload. Overwriting an existing note could erase its contents, so truncating redirection still prompts. Appending a line stays quiet under the default policy. Shell parsing is partial and bypassable. A silent result gives no assurance of safety.

## Host evidence

The [redacted checks](host-probes.json) cover the same nine runtime probes on two systems under one operator. We used temporary configurations and the Fern fixture. The Pi SDK packages on the second machine were aligned at version 1.0.3 after mixed versions failed to load. OpenCode used a temporary 1.18.34 binary there. The Windows Hermes environments failed setup. Linux checks used the installed Hermes source layouts, including an isolated test interpreter with MCP dependencies for the older checkout.

| Host | Observed | Limit |
| --- | --- | --- |
| Codex | App server called the MCP tool | Explicit request |
| Pi | SDK search and automatic context | Controlled session |
| Claude Code | CLI citation and pre-tool evidence | Scripted local model |
| OpenCode | CLI citation | Scripted local model |
| Hermes and MOA | Both registry dispatches returned the expected citation and digest | Shared registry, no council run or command enforcement |
| Antigravity | Managed entry discovered | Discovery only |
| Cursor | No editor run | Unverified |

## Reproduction

[PowerShell or bash] Run from the repository root with the [test prerequisites](../KIT-MAINTENANCE.md#test-prerequisites). The first command prints each rank. The host tests require explicit [trusted runtime paths](LOCAL-INTEGRATIONS.md#check-the-host-runtime). Run separately for each platform with a fresh XML and JSON path.

```
python -I -S -B modules/benchmarks/document_queries.py --details
python -B modules/guards/test-dry-run-gate.py
python -B -m pytest -q installer/tests/test_guard_inputs.py installer/tests/test_search_quality.py
python -B -m pytest -q -rs installer/tests/test_local_integrations.py --junitxml=../hosts.xml
python -B tools/host-coverage.py ../hosts.xml ../hosts.json --public
```

Keep raw XML private. The public exporter selects known test identifiers and outcomes. A skipped test cannot qualify a host. Compare each platform's results separately and retain the scope of each check.

## Field measurements

[PowerShell or bash] Choose private paths outside this checkout. The first command reads an existing [opt-in diary](INDEPENDENT-TRIAL.md#opt-in-ordinary-sessions), daily counters and issue submissions. Omit any unavailable inputs. The second counts unique GitHub reports in supplied screening snapshots after the supplemental cutoff.

```
python -I -S -B modules/benchmarks/field_progress.py --diary ../private.db --activity ../daily.sqlite --roster ../study/issues.json
python -I -S -B modules/benchmarks/screen_progress.py --cutoff 2026-12-27T14:43:00Z ../screen.json
```

Missing inputs produce null. Daily calls cannot establish a voluntary choice or session outcome. The 50-session target counts closed ordinary diary entries per host with normal search available. Compare model and arm coverage before drawing conclusions.

A bounded metadata check on 28 December 2026 returned 100 reports per language search, 500 distinct reports and 313 closed. Public GitHub searches used the bug label, ascending creation time and the interval after the cutoff through 21:35 UTC on 28 December. This partial screen cannot establish eligibility or completeness. The frozen [prospective protocol](PROSPECTIVE-RETRY.md) still has zero submissions. Run its original pinned checkout with the original receipt. New index code changes the runner digest. No new repair inference or independent replication is claimed.
