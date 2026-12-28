# Search, command review and host checks

## Finding the right guide

The [100 questions](../modules/benchmarks/document_queries.json) cover 20 project guides. Each question has one intended guide. Some answers also appear elsewhere. The development team wrote the questions after designing the changes. This measures retrieval on familiar documentation. It cannot establish performance on unseen projects or how often an assistant completes a repair.

| Measure | Earlier search | Revised search |
| --- | ---: | ---: |
| Intended guide at rank one | 75/100 | 87/100 |
| Intended guide in the first three passages | 90/100 | 93/100 |
| Mean reciprocal rank through ten | 0.8374 | 0.9122 |

Seventeen questions gained a first-place hit and five lost one. The losses concern memory retention, automatic Pi context, retry criteria, reproducing the guidance trial and selecting a procedure. Both systems returned the same ranking for every question. The combined input SHA-256 was `b5a3ab38784383d0c5118f0739a43fa316529d4fc0652812e509e0ad88a7f592`.

The [runner](../modules/benchmarks/document_queries.py) uses identical source bytes for both arms. It reproduces the 2,000-character windows, OR query and FTS5 ranking of `7739b3b`. It scores the first passage from the intended file, with zero for a miss in ten. For ?How do I undo an installation?? the removal guide moved from outside ten to first. On the smaller architecture, quick start and removal example it moved from ninth to first.

**Build a fresh snapshot from the original files** to get new boundaries. Use a new output path and verify citations before switching the host. Existing snapshots retain their stored text. Migration copies existing rows and only chunks newly supplied sources. Plain JSON record collections keep their BM25 path. The historical code benchmark again located a changed file in the first three for 107 of 120 changes, versus 91 for keyword search. [Study limits](BLIND-REPAIRS.md#extension-with-120-additional-changes)

The file reader prefers headings and simple top-level definition patterns. Long sections still split at paragraph, line or word boundaries. A single token longer than the limit can split. The reader uses simple heuristics. Offsets count decoded characters. When a matching excerpt starts later, `excerpt_offset` gives its position and `offset` still identifies the passage. The query uses a small English vocabulary and reranks up to 100 candidates by terms, headings, phrases and initial rank.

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
