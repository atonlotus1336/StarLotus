# Changelog

## Unreleased

- Add opt-in `--progressive` verification in `assistance.py` and `level_runtime.py` (`progressive_run`, fixed lean L1 prompts across L1–L5, early-exit, monotonic acceptance gate and L5 per-file decomposition in `review`). Across four local models on [20 unseen multi-file tasks](docs/PROGRESSIVE-LEVELS.md), held-out single-bug passes scaled from 9/48 (L1) to 26/48 (L5) versus 14/48 for legacy L5, and L5 decomposition solved 11/32 two-bug tasks versus 0/32 at L1–L4.

- [Experimental MemoryWeaver vector search](docs/LOCAL-INTEGRATIONS.md#optional-vector-snapshots) adds local CPU Flat and IVF snapshots with explicit k-means or e-means training. All setups keep vectors off by default.

- MemoryWeaver now treats punctuation and SQLite search operators in everyday questions as plain text. Searches can still use BM25 when a question includes a path, flag or question mark.

- [Reuse local guidance](docs/TASK-RUNTIME.md) over a private pipe, recheck indexed sources before reusing excerpts and schedule independent requests within a host budget. See the separate guidance, model and language measurements. Blood and Rust remain optional benchmark tools.

- [Auto and all five levels](docs/LOCAL-MODELS.md) now include reply budgets and writing guidance by default. Existing commands still work. The [revised pilot](docs/LEVEL-PROFILES.md) used 12.7% fewer total tokens. Validation lost two coding cases and Coordination gained four against the shared policy.

- Use [optional integrations](docs/LOCAL-MODELS.md#opt-in-skills) with either setup. Hosts can check pinned drafts together and request one correction. [Replay twelve conditions](docs/LEVEL-COMPONENTS.md) across three local model families. The combined setting did not improve the overall score.

- [Guide search](docs/SEARCH-REVIEW.md) recognizes simple word endings in headings and gives closely ranked sources more room in the first three hits. The [session audit](docs/REPOSITORY-STUDY.md#ordinary-sessions) separates reported outcomes from anonymous calls and covers the workspace reader.

- Choose Essentials or Advanced and opt into [five task levels](docs/LOCAL-MODELS.md). Existing recipes and explicit pack controls remain available. The [local pilot](docs/ADAPTIVE-RESULTS.md) found no consistent gain over search. Ordinary sessions can record setup and level separately.

- Refresh selected Python sources, withhold stale citations and record optional decision impact and correction time. [Compare file choices and regressions](docs/DECISION-RESULTS.md) and verify decision inputs from upstream Git history.

- Compare seven repository repair conditions with source citations, atomic edits, visible checks and locked hidden grading. Publish [paired results and follow-ups](docs/REPOSITORY-STUDY.md) and link opted-in ordinary sessions to local activity counters.

- Return complete file passages in search, preserve matched text within the context budget and refresh managed MCP readers across in-place upgrades. See [passage results and upgrade limits](docs/SEARCH-REVIEW.md#complete-passages).

- Improve document retrieval using section boundaries, intent terms and heading matches. Publish the [100-question comparison, host probes and field reporting instructions](docs/SEARCH-REVIEW.md).
- Request advisory review for destructive Git operations, truncation, dynamic executables and shell pipelines. Support both Hermes registry layouts in the optional host tests.

- Add [optional provider controls](modules/execution-providers/README.md#optional-owner-controls) for owner grants and revocation, shared instructions, sandbox enrollment and pinned reviewers. Block incomplete Orca worker diagnostics.
- Add a [prospective multilingual repair protocol and intake tools](docs/PROSPECTIVE-RETRY.md). Report [historical results and provider timing checks](docs/REPAIR-RESULTS.md) separately from the pending study.

- Add [safe index migration, project context and optional daily counters](docs/REPAIR-WORKFLOW.md). Review proposed Python repairs against visible tests before grading them.
- Publish [three-model repair results](docs/REPAIR-RESULTS.md), including failed and withheld attempts, the conditional retry follow-up and an offline score check.

- Include command guard checks in Essentials. Publish lossless WebP diagrams and offer language decks separately.
- Use a generic local messaging surface in Hermes and remove repeated Orca error handling.

### Evidence and installation

- Report [450 repair attempts and 75 separate follow-ups](docs/PAIRED-ISSUES.md) with offline score checks. Record the [frozen Windows and Linux runs](docs/EVIDENCE.md#local-verification-on-december-26-2026) and the outstanding independent trial.

- Choose guidance by task. [Compare the five levels](docs/LEVEL-TRIALS.md) and review [benchmark results](docs/EVIDENCE.md) before enabling optional features.
- Clarify which host files are excluded from public downloads. Add checks for catalogue drift, local links and release metadata.
- Add structured command review and tests for malformed requests.

### Earlier changes on the public branch

- Add a [DeepSeek Harness search check](tools/dsh/README.md) with an offline example, an opt-in headless client and verification of both the call and the citation.

- Add reversible host registration, an Essentials ZIP and a [local project walkthrough](docs/LOCAL-INTEGRATIONS.md).
- Bind core operations to project tools, session storage and approved worker proposals. Missing bindings now report their limits.
- Add indexed search, longer graph paths, optional local LSA embeddings and token measurements.

## Open-source licensing

- Licensed original StarLotus materials in this version under GNU GPL version 3. See the [license](LICENSE), [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md).

## Performance and verification

- Each of the then-current 43 Understand links opens with a definition and what the part adds to a harness. The 28 packs available at that stage carry the explanations offline.
- Choose `execution-efficiency`, `verified-execution`, `change-preview` or `project-review` individually or use the `performance` profile. The tools run locally. Installing guidance starts no service and grants no write access.

## Execution safety and shared memory

- [Machine Roles](docs/parts/topology/README.md) includes an offline Execution Inspector for one run and checks storage ownership across machines.
- [MemoryWeaver](docs/parts/memoryweaver/README.md) applies local SQLite metadata batches atomically and preserves unrelated fields across sessions.
- [Orca Workers](docs/parts/orca/README.md) explains safe retries. The client tests simulate rejected launches, lost responses and failed stops without starting workers.

## Reliability and runtime compatibility

- [Recipe Miner](docs/parts/recipe-miner/README.md) protects existing history and keeps concurrent drafts separate.
- [Memory Digest](docs/parts/memory-digest/README.md) can refresh on startup when the snapshot is stale. The option defaults to off.
- [Orca diagnostics](docs/parts/orca/README.md) now explain missing runtime components and mismatched trial records without starting workers.

## Local MARM retrieval

- The optional [MARM pack](docs/parts/marm/README.md) now includes a Python utility, an example project and a missing-link check. Existing projects keep their settings until they choose to integrate the update.

## Read a guide before you install

- Each of the [39 parts](docs/parts/README.md) opens with its own use case. Smaller archives include the same explanations and examples.
- The n8n guide separates checking API access from building a workflow and verifying a draft.


## Module guides

- [Browse the 39 explanations](docs/parts/README.md), jump to installation or configuration, and read the selected examples offline from a pack ZIP.

## Universal project installer

- [Install selected packs or the full kit](docs/UNIVERSAL-INSTALL.md) with project guidance, host detection, automatic backups, verification and rollback.

## Pack controls

- Added [per-part and per-host controls](docs/PACK-CONTROLS.md), automatic guidance on accepted turns and editable instructions in selected archives.
- Public tests now identify missing maintainer dependencies. A portable verification checks the bundled execution settings independently.

## StarLotus

- StarLotus uses its own package names, settings directories, environment variables, archive folders and schema identifiers. Start with a [fresh installation](GETTING-STARTED.md#installing-alongside-an-earlier-kit).
- Historical qualification records use the public namespace for readability. Measurements and source digests in those records describe earlier builds. The current installer uses its own source manifests and checks.

## Earlier kit changes

### Documentation and human understanding

- Added worked examples, expected outcomes and failure checks to all 39 part guides.
- Added a [walkthrough](docs/ARCHITECTURE.md) connecting task selection, T0–T4 execution, S0–S4 review, completion evidence and reply style.
- Clarified the manual Master Index template and the separately supplied retrieval gateway. The set of 24 file selections and eight profiles is unchanged.

### Modular preview

- Store selector ZIP entries uncompressed for reproducible checksums across operating systems.

- Added the Adaptive Communication Layer with automatic first-turn routing across eight SDK adapters and a generic prompt interface.

- Licensed original kit materials for free personal, noncommercial use. Businesses and other organizations need separate written permission. Redistribution still requires permission.
- Updated adaptive scheduling and reviewer references. Added checks for host interfaces, capacity limits and harness aliases.

- Added 39 capability cards grouped by upgrade, with a shared integration layer.
- Added eight starter profiles and 24 individual file selections. Examples and
  contracts retain their own labels. The existing managed installer remains available.
- Added a dry-run selector that checks file hashes and writes only new archives.
  The selector leaves runtime activation and credentials to the recipient.

### Added

- `tools/check-doc-counts.py`: runs the dry-run-gate suite and fails when
  README.md, modules/guards/README.md, AGENTS.md or KIT-MAINTENANCE.md
  states a different test count, or when one of their count phrases is
  reworded away. `--selftest` replays the failing inputs.
  `verify-release-readiness.py` reports a stale count as a HOLD.
- `.githooks/pre-commit` runs `tools/check-doc-counts.py` when the guards
  suite or a doc that states its count is staged. It checks the staged
  copies, so a partial stage is judged on what the commit will contain.

### Fixed

- README.md part table said the guards self-test has 32 cases; it has 67.

- Guards hook: `MultiEdit` (`file_path`) and `NotebookEdit` (`notebook_path`)
  now reach the same protected-write check as `Write`/`Edit`. Before, the
  hook ignored both tools even when the registered matcher included them.
  The README matcher example now lists both tools. 4 new replayed cases
  (67 total).

- Guards policy `1.1.0-template` + hook v3 (2026-10-15): the
  truncating-overwrite rule no longer fires on appends (`>>`), stream merges
  (`2>&1`), arrows (`->`, `=>`) or redirects into temp/scratch folders; the
  embedded fallback's docker rule no longer matches read-only commands that
  merely name the service; heredoc bodies written to plain documents and
  read-only search segments (grep/rg/findstr/Select-String) are not scanned;
  a safe prefix (`ls`, `cat`, `echo`...) no longer exempts a chained, piped
  or heredoc command. 31 new replayed cases (63 total).
- Adaptive parallel `on` and `off` now use the same recipient-adapter
  transaction and verify external state before changing paper state.
- Failed compensation reports `FAILED_ROLLED_BACK` only after exact runtime
  and paper-state restoration; uncertain restoration fails closed as
  `ROLLBACK_INCOMPLETE`.
- The operational switch CLI now loads explicit recipient adapters, returns
  nonzero when they are absent, and ships in adaptive-v2 stage, upgrade,
  rollback, and uninstall operations.

## 2.2.0

### Added

- Inactive adaptive v2 execution and staged reviewer-admission templates beside
  the unchanged v1 max-two read-only profile.
- Twelve catalog-bound career methods, symbolic temperament modifiers, and a
  closed career-Shadow result schema without Council team or voting behavior.
- Provider-free execution, reviewer, career, source-parity, staging, backup, and
  rollback checks through generic capability ports.

### Compatibility and safety

- V1 validators and historical lifecycle receipts remain unchanged.
- Installation and upgrade do not alter recipient configuration, memory,
  activation records, runtime receipts, providers, models, or services.
- The recipient's S selector and review controller remain the only owners of
  reviewer membership and authoritative completion.

## 2.1.0

### Added

- Optional, inactive-by-default additive parallel observation profile for two
  independent read-only children, parent-only completion, serial fallback, and
  provider-free feature conformance.
- Orca observation-only contract and release documentation. No Orca command,
  launch, approval, review, completion, or polling authority is shipped.

### Compatibility and safety

- The shared protocol, adapter capability manifests, default harness activation,
  provider routing, and production state remain unchanged.

### Distribution

- Added scoped proprietary terms for Kit-Proprietor-authored materials, a private
  recipient policy, and third-party license notices that preserve upstream
  rights.
- Recipient builds and release readiness now fail when required distribution
  notices are missing. Public distribution is not authorized.

## 2.0.1

### Added

- Provider-independent evidence collection and integrity enforcement for actual
  Git changes, test execution, deletion evidence, and reviewer acceptance packets.
- Governed Prime/OMP coordination dependencies, task authorization, usage
  accounting, recovery, checkpointing, and verified-success handling in the
  private system snapshot.
- Complete isolated restore dependency closure, including the Ponytail skill,
  current runtime schemas, image lock, and RPC fixture.

### Fixed

- Release qualification now derives the stable tag from the current SDK version,
  preserving older published tags instead of requiring them to move with HEAD.
- Snapshot restoration verifies the exact bytes written by the exporter across
  Windows and Linux rather than normalizing line endings before hashing.
- Native recovery resolves .NET, NuGet, temporary, and WSL paths from the host
  environment instead of fixed machine locations.

### Safety

- Automatic evaluation remains governed by the existing policy and capability
  owners; provider activation, model routing, and production state are unchanged.
- Historical qualification receipts and the published `v2.0.0` tag remain
  immutable. Version `2.0.1` requires fresh committed-source qualification.

## 2.0.0

### Added

- Shared finite-goal evaluator and CLI with evidence-bound boolean checks,
  mandatory human usability, timed goalposts, and regression protection.
- Explicit T4 autonomy intent, evidence-gated lower execution lanes, and
  independent S0-S4 review classification with guarded reviewer admission.

- A versioned universal orchestration protocol and one deterministic shared core.
- A thin-adapter SDK plus reference adapters for Hermes OS, OpenCode, Pi,
  Antigravity, Codex, Claude Code, MOA, and Cursor.
- Provider-free conformance, fixed-envelope attribution, call accounting, and
  fail-closed activation/rollback contracts.
- Dry-run-first install, connect, doctor, verify, upgrade, rollback, uninstall,
  and deterministic offline-bundle lifecycle.
- Native Windows and Linux/WSL clean-room qualification with identical payload
  and archive bytes.
- A provider-free, rollback-backed token-compute activation module shared by all
  eight adapters, plus fail-closed Cursor prompt admission.

### Compatibility and safety

- v1 remains an immutable rollback point and protocol generation 1 remains
  negotiable.
- Major upgrades are never automatic; recipient data, credentials, and unmanaged
  files remain recipient-owned.
- Source qualification does not activate any harness, provider, model, service,
  or production profile.

### Publication state

- The installer and adapter matrix use `2.0.0`. Tagging and publication require
  a verified source commit and release approval.
- The GitHub repository is currently private. The public client bundle remains
  the supported disclosure boundary because historical Git objects are not a
  public-release surface.

## Historical changes — patched ecosystem release

### Added

- Optional Prime Agent and oh-my-pi integration contract with disposable
  worktrees, patch-only output, and Hermes-controlled verification.
- Optional daily, weekly, and monthly maintenance contract gated by successful
  backups, sandbox-only analysis, required evidence, and human confirmation.
- Deterministic self-tests for both new policy modules.
- Solo-PC default topology with disabled optional VPS and second-PC profiles.
- Direct Telegram adapter, sender allowlist, setup guide, and failure map.
- Small-model cold-start instructions and an honest local 8B reference result.
- Checksum-bound Prime/OMP preparation and a backup-gated maintenance runner.
- Private 311-file implementation snapshot covering the real Prime Agent bridge,
  Oh My Pi worker runtime, Hermes Telegram tooling, auto-learning, autoexperiment,
  verified maintenance, and backup/restore operations.
- Deterministic snapshot exporter, SHA-256 manifest, and dry-run-first restore tool.
- Prime/OMP diagnostics that distinguish MCP connectivity, stale session tool
  snapshots, and canonical OMP runtime readiness.
- Advisory receipts for optional Prime delegation and Prime-governed OMP use.
- A dry-run-first initializer for the gitignored maintainer privacy policies
  required by the pre-commit tripwire.
- A clean-recipient Prime/OMP restore and Hermes-overlay acceptance gate, plus
  documentation separating the public contract-only payload from the full-Git
  bridge restoration path.

### Fixed

- Replaced the sanitized fixed WSL distribution label with a required
  `__WSL_DISTRO__` restore placeholder so recipient containment policies bind
  to the actual client distribution.

- Prevented Windows callers from producing false OMP runtime failures by
  dispatching the feasibility probe into the configured WSL runtime.
- Prevented `tool_search` and the immutable OMP runtime lock from being used as
  live availability authorities.

### Security and snapshot boundary

- The private repository now preserves real implementation code and operating
  policy while excluding credentials, `.env` files, caches, runtime ledgers,
  generated reports, machine evidence, memories, projects, and backup contents.
