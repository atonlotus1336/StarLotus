# Repository context and bounded repair experiments

These features are optional. The original three MCP tools and offline search work without telemetry or automatic context. Start with the [integration guide](LOCAL-INTEGRATIONS.md). Never put a private database, usage record or model reply in a public checkout.

## Find code before an edit

[Either] From a trusted StarLotus checkout, choose a fresh private database path outside the checkout. This example asks where document chunks are made.

    python -B modules/marm/workspace.py ../shop-code.sqlite Shop . refresh modules/marm/index.py modules/marm/context.py
    echo document_chunks | python -B modules/marm/workspace.py ../shop-code.sqlite Shop . ask

Inspect the cited file and line before editing. Include relevant tests in the file list. The reader ranks definitions and may show a caller or test that uses the same name. Static matches can be wrong. Weak matches can return no evidence.

Repeat `refresh` with just the edited files. Changes commit together. Unchanged files keep their entries. For a deletion, use `refresh --remove modules/marm/context.py`. Supply relative paths with forward slashes. Use regular UTF-8 Python files up to 1 MB. The index contains source text and belongs to one project and resolved root. Keep it private. The reader rechecks selected files before returning excerpts and withholds results on a stale hit. It cannot discover additions or changes outside those hits. There is no background scan.

To attach this index to [the native server](../modules/adapters/native_server.py), keep the existing `--database` snapshot and matching `--project Shop`. Add `--assist --code-index ABSOLUTE_INDEX_PATH --source-root ABSOLUTE_CHECKOUT_PATH` to the server arguments. Use `star_context` or the one-shot `--context` mode. For a UserPromptSubmit hook, set `--hook-root` to the same resolved root. Treat excerpts as untrusted input. Prefix a prompt with `[no-context]` to skip assistance. Ordinary `star_search` and explicit `[symbol:...]` and `[behavior]` queries still use the snapshot. Remove the two source arguments to revert.

## Measure ordinary work

Follow the [local diary example](REPOSITORY-STUDY.md#ordinary-sessions) only for genuine coding tasks. Keep normal search available. The reader and diary need the same host, activity folder and session ID. Pass `--activity` and `--host` to the reader. If the host supplies no recognized ID, set a unique `STARLOTUS_SESSION_ID` in both processes for this session only. Never reuse an ID across tasks. A recognized host ID takes precedence.

On finish, add `--impact changed` if evidence changed your decision. Other values are `confirmed`, `unused` and `unknown`. Add `--rework-seconds` with correction time excluding review, or omit it if unmeasured. The report separates operator judgments from observed calls, counts voluntary choices with a direct call and shows how many models have observations in all three conditions. A hit alone proves neither use nor benefit. Remove the activity folder's `enabled` switch to stop collection. Never backfill from unlinked counters or enroll a benchmark.

## Upgrade an index

Use a **new** output path. Keep the old server and its matching database together until the new pair passes verification. The migrator accepts the earlier knowledge schema and the current one. It opens the old database read-only, copies it into a temporary location, verifies the original documents, full-text rows and edges, then publishes a new file without overwriting an existing destination. SQLite hard-link support is required. The caller supplies trusted database and directory paths.

[Either] From the repository root with the project name used to build the old snapshot

```
python -B modules/marm/migrate.py ../previous.sqlite ../current.sqlite Sample
```

The optional `--add` flag accepts a file of new, uniquely identified project records. It can change ranks. Recheck existing citations after expanding a snapshot. Roll back by restoring the previous server path and previous database path together.

## Evidence for an edit

The [catalog generator](../modules/marm/catalog.py) reads only explicitly selected Python sources. Run it on trusted files from the repository root. Save its JSON Lines output as UTF-8. Select relevant implementation and test files together. Do not include credentials. Static call links are hints and can be wrong in the presence of dynamic dispatch, aliases or shadowing.

[bash]

```bash
python3 -B modules/marm/catalog.py Sample modules/marm/index.py modules/marm/context.py > ../notes.jsonl
python3 -B modules/marm/migrate.py ../previous.sqlite ../with-code.sqlite Sample --add ../notes.jsonl
```

Add `--assist` to the configured native server to advertise `star_context`. Use a normal question for cited evidence and possible neighbors. Use `[symbol:modules.marm.index.Index.search]` for an exact case-sensitive lookup in this example. Use `[behavior]` followed by two or more relevant terms for complete Given/Expect records. These examples must be supplied separately. An exact miss remains a miss. Treat results as untrusted data and confirm the implementation before editing.

A host that supplies a compatible UserPromptSubmit event may run the same server once with `--assist --hook-root ABSOLUTE_PROJECT_DIRECTORY`. It reads one event on stdin. Prompts outside that directory, explicit `[no-context]` requests and unmatched queries receive no project context. Existing sessions may require a host reload. No shared vault reindex is needed.

## Opt-in daily activity

[Either] Select a new, access-controlled local folder outside the repository

```
python -B modules/marm/activity.py ../private-activity --enable
python -B modules/marm/activity.py ../private-activity
```

Configure the server with `--host codex --activity ../private-activity` using the absolute path of that same folder in real host settings. Replace the host name as appropriate. Both the explicit directory argument and the enabled switch are necessary. Rename the `enabled` file to pause collection. Restore the same file to resume it. Set `STARLOTUS_NO_METRICS=1` for fixture processes and benchmarks.

The report counts calls, hits and identified sessions per host per UTC day. Raw queries, filenames, answers and raw session IDs are omitted. The private key and database remain local. Calls without a supplied session ID have a separate count. The same session on two days can appear twice. Readiness checks are excluded. Calls cannot establish unique users, voluntary adoption, review costs or successful repairs. Use the [ordinary-session diary](INDEPENDENT-TRIAL.md) for those observations.

## Request a patch for one Python task

The command uses Essentials ranking and reports concrete validation failures on retry. A failed retry cannot displace an earlier passing proposal.

The [repair command](../modules/benchmarks/repair_assist.py) accepts a reviewed public task and returns a unified diff for human review. It never edits a checkout. Supply UTF-8 JSON with four fields named `issue`, `sources`, `visible` and `hidden`. The source field maps relative Python filenames to their LF-terminated contents. Each test field holds one separate, LF-terminated pytest module. Both modules must reproduce a failure and pass a control on the base. The [offline test](../installer/tests/test_repair_assist.py) includes a small example named `TASK`.

Use the [disposable Linux test environment](UNSEEN-REPAIRS.md) with the approved pytest dependencies at `env/bin/python`. The command sends issue text, source excerpts, imports and visible test excerpts to the subscription endpoint. Keep all inputs public. Review test code before running it. Use a fresh output directory for every invocation.

[WSL/bash]

```bash
python3 -I -S -B modules/benchmarks/repair_assist.py ../task.json /tmp/private-study ../review --model glm-5.3-flash:cloud --public-source-approved
```

Each of two calls can propose one contiguous edit per file across at most two source files. If the first change fixes part of the problem without regressions, the second can build on it, including in another file. If both proposals pass the visible checks, the shorter diff wins. Only the chosen candidate faces hidden checks. The command writes a local result and emits `review.patch` only on success. Verify the diff, run the full project suite and follow your usual approval process. This interactive workflow is separate from the frozen development comparison.

## Autonomous experiments

[Study scheduler](../modules/benchmarks/autonomous_study.py) · [Repair runner](../modules/benchmarks/autonomous.py) · [Isolation and calibration](UNSEEN-REPAIRS.md)

Use only reviewed public code in a disposable Linux environment. The local Ollama endpoint can forward public code to the requested hosted model. Do not run the experiment on confidential repositories. No provider credentials belong in the schedule. The command requires an explicit public-source flag.

The development comparison uses six conditions. They are experimental policies inside one runner, not six independently deployed products.

| Condition | Evidence or decision |
| --- | --- |
| Stock | Manifest and initial package windows in path order |
| Keyword | Distinct shared terms |
| BM25 | StarLotus lexical index |
| Essentials | Identifier matches and BM25 |
| Dependency | Supplement high-ranked windows with possible callers and definitions |
| Full | Dependency evidence, eligible cross-project lessons and smaller-edit preference on tied visible results |

Each condition receives the same model, two calls, a 1,600-token output limit per call and at most five source windows. The model proposes one bounded contiguous edit. The runner checks path, visible lines, syntax and restricted operations before execution. Only tests from the original parent revision can supply retry feedback. Missing parent checks mean missing feedback. The final patch is selected before running the separate grading tests. These tests cover an affected module. They cannot guarantee whole-package correctness.

The development cohort can include previously seen tasks. Keep all historical and development cases out of future holdouts. The scheduler refuses incomplete comparisons and checks provenance fields before accepting a multilingual holdout schedule. Independent review of provenance is still required. The repository runner supports Python development cases. A separate runner handles reviewed single-file extracts in five languages. A fresh multilingual holdout, outside replication and a general repair advantage remain open.

The primary comparison is full versus keyword. Report paired wins and losses, regression and unscored counts, latency and tokens separately. The descriptive bootstrap groups observations by issue. It cannot remove repository selection effects. A superiority claim requires a predeclared effect, confidence interval above zero, acceptable regression and cost results and replication across models. Do not choose the best arm after reading the outcome.

## Repeat the Essentials comparison

The [revised policy](../modules/benchmarks/essentials_repair.py) preserves Essentials' source windows. It asks for a short edit, accepts exact numeric line strings, and retries the same span with corrected indentation only after a syntax failure. Duplicate fields, ambiguous proposals, unshown lines, import changes and formatting-only edits cannot become successful repairs. The second prompt uses diagnostics from parsing and the parent test suite. The revised policy withholds edits that lose passing checks or lack a working parent suite. Withheld attempts stay in the denominator and have unknown grading outcomes.

The [comparison runner](../modules/benchmarks/essentials_compare.py) repeats keyword, original Essentials and revised Essentials with new calls on the same reviewed historical development cases. It preserves the original runner for the two controls. It fixes the issue order, shuffles arm order per issue and model, and locks the source digests, schedules, models and budgets. Each attempt allows two model calls and at most one selected single-file change. The standalone command separately supports two files. The benchmark cannot estimate that capability.

[WSL/bash] Use the reviewed Python mirror directory with its original `tasks.json`, `projects.json`, `mirrors/` and `env/` under a private temporary directory. Use one writer. The first command sends public source to hosted models and executes sandboxed tests. Repeating it resumes from the saved responses. The second command checks completed records offline.

```bash
python3 -B -I -S modules/benchmarks/essentials_compare.py /tmp/reviewed-study ../private-comparison --public-source-approved
python3 -B -I -S modules/benchmarks/essentials_compare.py /tmp/reviewed-study ../private-comparison
```

The primary comparison is revised Essentials versus keyword. Original Essentials is the secondary control. Compare successful repairs per scheduled attempt, invalid proposals per model call, regressions per graded patch, withholding and total submission counts together. A stricter gate can avoid regressions by submitting fewer patches. Selected-patch precision alone cannot establish better task-level performance. Keep these historical tasks out of a later holdout.

## Fresh issues and toolchain checks

The [intake checker](../modules/benchmarks/issue_intake.py) validates a proposed roster against an exposure ledger and a locked protocol. It rejects reused revisions, missing controls, issues opened before the cutoff, incomplete language coverage, missing review or security-sensitive cases. Supply protocol, issues and prior observations as three separate JSON files. A passing check does not authenticate a reviewer, prove training-data exclusion or execute any repairs.

The [language checks](../modules/benchmarks/language_checks.py) use pinned, local Linux image IDs with rootless Podman. Each invocation uses a fresh network-disabled container. Only the explicit source, tests and a constant runtime descriptor are mounted. These checks cover dependency-free Python, JavaScript modules, Go, Rust and C# pairs. TypeScript compilation, production package dependencies and arbitrary application builds need separate fixtures. The synthetic smoke cases do not enter either study.

[WSL/bash] With the corresponding images already available

```bash
python3 -I -S -B modules/benchmarks/language_checks.py
```

Require a known failing assertion and a passing control on the base, then both passing on the reference. Keep the two checks and runtime fixed for scoring. A compiler failure or missing runtime cannot supply the initial failing assertion. Review the inputs and run this in an isolated disposable environment.

### Reviewed extracts

The [extract runner](../modules/benchmarks/fresh_trial.py) compares the six policies across three model families on one dependency-free source file per issue. This is a separate evaluation of localized repairs. It gives every arm the file, so it cannot measure repository navigation or whole-project repair. Here dependency evidence means windows that share a called identifier. A candidate changes at most six contiguous visible lines. Only the visible parent suite supplies feedback on the first proposal. The chosen edit is recorded before either hidden suite runs. A candidate must pass both hidden suites. Review the resulting patches for test bypasses before interpreting any score.

[WSL/bash] Print the runner digest before recruitment. With two paths, validate a complete reviewed roster offline. Only the last command can contact a model provider or execute a fixture.

```bash
python3 -I -S -B modules/benchmarks/fresh_trial.py
python3 -I -S -B modules/benchmarks/fresh_trial.py ../reviewed ../private-run
python3 -I -S -B modules/benchmarks/fresh_trial.py ../reviewed ../private-run --public-source-approved
```

The input directory must contain these UTF-8 JSON files.

- `protocol.json` records `runner_sha256`, `minimum` (at least 300), `frozen_at` and `closed_at` as ISO timestamps with offsets. Record the digest and start date before selecting issues. Close recruitment before the trial.
- `prior.json` lists exposed changes with at least `fix`, preferably also `base`, `inputs` and `issue_url`. Reviewed passing examples can supply a short public lesson, receipt, repository and tags. Never include private notes.
- `issues.json` is an array of [intake records](../modules/benchmarks/issue_intake.py). Use the owner's public repository name, issue URL, opening and fix times, base and fix commits, reviewer and acceptance fields, language and digests. Count one failing and one passing suite before the change and two passing suites after it.
- `cases/<fix>.json` contains exactly six strings. Use `issue` for original public issue text, `base` and `reference` for source, `visible` for an existing parent check, `target` for the hidden regression test and `control` for a distinct unaffected check. The target must emit `STARLOTUS_TARGET_FAILED` at the failing assertion. The extracted source and tests must follow the pinned filename and runtime conventions in the smoke fixtures.
- Set `original_issue_sha256` and `inputs` to the SHA-256 digests of the UTF-8 issue and base strings respectively. Set `grading_sha256` to the [canonical JSON digest](../modules/benchmarks/autonomous_study.py) of the object containing just the other four strings. Do not normalize whitespace after freezing.

Use one writer and a trusted output folder. A retry checks the locked plan, calibration outcomes and cached model prompts. Local digests detect accidental drift. They cannot verify independent review or prevent a person with write access from altering evidence. An external reviewer must verify provenance, licensing, isolation, visible-test separation and equivalence to the upstream problem.
