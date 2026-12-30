# Repository repair and coding decisions

This historical pilot asks where evidence changes a proposed edit and whether the edit fixes a bug. The model receives a short public change title and source excerpts. It cannot inspect the reference patch, run tools freely or ask for more files. That makes this a bounded repair task. The [prospective study](PROSPECTIVE-RETRY.md) has its own enrollment rules and a different unit of analysis.

## Results

Thirty changes contributed 60 case and model pairs. Each pair has seven conditions. Shared first calls and identical requests are reused, so the 420 rows are dependent comparisons. File and line counts below use **30 distinct changes**. Edit and outcome columns use **60 attempts per condition**.

| Condition | File hit | Line hit | Invalid | Accepted | Edited an upstream file | Solved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock with lookup | 14 | 2 | 32 | 8 | 4 | 0 |
| Keyword | 18 | 1 | 37 | 6 | 4 | 0 |
| Indexed | 26 | 6 | 43 | 3 | 1 | 0 |
| Automatic context | 24 | 4 | 37 | 8 | 4 | 0 |
| Essentials | 24 | 4 | 35 | 8 | 4 | 0 |
| Keyword with retry | 18 | 1 | 36 | 9 | 5 | 0 |
| Essentials with retry | 24 | 4 | 37 | 8 | 4 | 0 |

A file hit means the displayed source included at least one file changed upstream. A line hit requires an overlapping original line. Insertions use the preceding line, or line one at the beginning. These are proxies. A different repair can be valid. An accepted edit cleared the visible checks. A successful repair also passed all required hidden tests without losing a passing test or changing a skip.

Compared with keyword, Essentials changed the displayed symbol set in 36 of 60 comparisons, the edited file set in 6 and the selected patch in 7. That last count includes cases where only one condition selected a patch. With matched retries, the patch differed in 9 of 60. Essentials used 112 logical calls with retry, up from 60. Keyword used 114, up from 60. Extra calls produced no wins for either strategy.

**No repair passed.** Of 420 outcomes, 257 were invalid, 86 unchanged, 25 restricted and 2 vetoed. The other 50 cleared parent checks but remained unsolved. None of those 50 lost a previously passing hidden check. Gemma accounted for 44 of those outcomes and Qwen for 6. This provides no evidence of superior repair performance or general regression safety. Of 303 distinct saved inference responses, 83 reached the output limit. Increasing the limit and testing stronger models are hypotheses for the next study.

### Development follow-ups

- With Gemma alone, choosing executable lines in matching functions and using one numbered replacement raised line coverage from **4 to 13 of 30**. Both methods reached a changed file 24 times. Invalid proposals fell from 13 to 11. The new method also had four parent vetoes, four restricted proposals, three unchanged proposals and eight graded patches. No repair succeeded. This combines two changes and reuses the same cases. It cannot identify which change helped.
- In a separate run, Gemma generated one public API comparison per task. Two passed on both versions. The other 28 failed on the reference. None reproduced the bug and passed on the fix. These generated checks never selected or graded the repairs.

## What the comparison measures

The source comes from [humanize](https://github.com/python-humanize/humanize) (9), [pydash](https://github.com/dgilland/pydash) (8), [tomlkit](https://github.com/python-poetry/tomlkit) (8), [python-semver](https://github.com/python-semver/python-semver) (4) and [prettytable](https://github.com/prettytable/prettytable) (1). Screening used reviewed non-merge changes with a changed test module and at most 65 added and removed Python source lines. Only one reference changed two source files. This sample cannot support a general multi-file or multilingual claim. Historical titles can reveal hints. Model training exposure is unknown.

The selected parent test modules passed 8,306 checks in aggregate. The updated modules produced 127 failing checks across the 30 original snapshots. The upstream fixes passed both suites. Tests from a single selected module are narrower than a full project suite. The runner uses package source and test trees, with version placeholders for two packages and test helpers for semver. Calibration and patch selection use separate stages.

Every condition gets one ordinary literal term lookup first. Up to two more passages come from file order (stock), term overlap (keyword), StarLotus search (indexed), automatic context or automatic context with static call links (Essentials). Missing slots fall back to term overlap. The source budget is three 16-line blocks of up to 710 characters each. Stock is a scripted control. The recorded symbols overlap displayed lines and do not prove attention or reasoning.

The prompt requests at most two edits, each on a different file. The validator checks source hashes, shown lines, syntax, imports, calls, function signatures and nontrivial changes. It rejects the entire proposal if any edit fails. Only keyword and Essentials have additional retry conditions. Both reuse the first call and allow exactly one correction following rejection, with parent-only feedback. Each choice is written before hidden grading. The runner never edits a checkout. It executes candidates in the existing Linux test namespace. Use only reviewed inputs in a disposable environment.

Gemma 3 4B and Qwen3 1.7B ran locally with temperature zero, seed 107, 4,096 context tokens and a 192-token output limit. An interrupted Qwen run resumed with cached replies after 17 completed cases. The remaining calls ran on a second system with the same model digest and a different local inference runtime. Both systems reproduced the same scores from the saved responses. A cached call contributes its original tokens and duration to each condition using it. The reported times measure inference requests, excluding retrieval, tests, interrupted requests and human review. They cannot compare machine speeds or establish daily productivity.

## Check the evidence

[PowerShell or bash] Run from the repository root with Python 3.11 or newer.

    python -B modules/benchmarks/repository_report.py docs/repository-pilot.json
    python -B -m pytest -q installer/tests/test_repository_study.py installer/tests/test_session_evidence.py

The [paired data](repository-pilot.json) gives public revisions, model digests, ordered field names and measurements. Each model maps a fix revision to seven rows in the listed arm order. The report checks completeness, matched cases, common retrieval results across models and retry counts. It recomputes totals, edits relative to the matching keyword condition, wins and losses. Rejected proposals stay in the denominator. No patch and an unchanged file set can compare equal when both proposals are rejected.

A local replay additionally checks regenerated prompts against request digests, response receipts, cited files, decisions and sandbox grades. These checks cannot authenticate inference or replace outside replication. Private captures, patches, session identifiers and prompts are excluded.

### Reproduce with reviewed mirrors

Use a disposable Linux environment with Python 3.12, Git, Bash, working unprivileged user and mount namespaces, and the prerequisites in [the sandbox script](../modules/benchmarks/holdout_sandbox.sh). Use an empty private directory under /tmp. Place the five bare mirrors in its mirrors subdirectory under the short names in the roster, each with a .git suffix. Create a Python environment in env there. Use pytest 8.4.2 with Babel, colorama, freezegun, hypothesis, pytest-asyncio, pytest-lazy-fixtures, pytest-mock, python-dateutil, pytz, tzdata and wcwidth. Dependency drift can change test collection. No test tree or mirror is bundled.

Use a JSON array of mirror triples (short name, full local head revision, package prefix) and a reviewed JSON array of public fix IDs in roster order. The prefixes are `src/humanize/`, `src/pydash/`, `src/prettytable/`, `src/semver/` and `tomlkit/`. The selector searches up to 900 commits per head. Check the candidate list before calibration. Use the recorded model digests with local Ollama. No external model endpoint is supported.

[WSL/bash] Set `study` to that private directory and run from the checkout.

    b=modules/benchmarks
    python3 -B "$b/repository_cases.py" "$study" "$study/repos.json" --reviewed "$study/review.json"
    python3 -B "$b/repository_study.py" "$study" gemma3:4b
    python3 -B "$b/repository_study.py" "$study" qwen3:1.7b
    python3 -B "$b/repository_probe.py" "$study" gemma3:4b
    python3 -B "$b/repository_focus.py" "$study"
    python3 -B "$b/repository_report.py" "$study/counts.json" --export-from "$study"

Append `--replay` to each model command to use saved responses without contacting a model. Keep the original environment and files for replay. A changed source tree, code digest or choice requires investigation. No run should overwrite a previous record.

## Ordinary sessions

The separate diary is for genuine work with normal search available. The operator must opt in and report the outcome. The host reader must use the same enabled counter directory and stable session ID. Codex, Hermes and Claude Code supply different environment variables. A missing ID prevents enrollment. An unlinked call cannot be assigned retrospectively.

[WSL/bash] Example for a real task from a shell with the same session environment. Choose a private directory outside the repository. Use the existing diary and activity directory if already initialized. Substitute the host, arm, model, outcome, choice, review seconds and citation assessment for the actual observation.

    python3 -B modules/benchmarks/field_sessions.py "$diary" init
    python3 -B modules/marm/activity.py "$activity" --enable
    reader=modules/benchmarks/session_evidence.py
    python3 -B "$reader" "$diary" start "$activity" codex essentials "$model" --ordinary
    python3 -B "$reader" "$diary" finish "$activity" codex passed voluntary 25 correct --ordinary
    python3 -B "$reader" "$diary" report
    python3 -B "$reader" "$diary" audit "$activity"

The read-only audit lists every reader host, including workspace, even when a diary is empty. Enrolled and closed counts cover ordinary work with normal search available. Linked sessions have a measured call between enrollment and completion. A hit and a reported change in the same session cannot establish causation. Raw calls without an ID appear under `unlinked_calls`. When a client supplies no native ID, set a unique `STARLOTUS_SESSION_ID` before starting that session and share it with the reader and diary commands. Never reuse an ID across tasks.

Recording remains local. The diary stores keyed aliases, outcomes and counts. The new join subtracts the opening counters and accounts for UTC date changes. It separates closed sessions with and without matching calls. Zero matching calls cannot tell us whether search was unused or the reader lacked the session identity. Removing the enabled switch stops recording. Changing the key invalidates an open linkage. Test and benchmark traffic must use `STARLOTUS_NO_METRICS=1`. Never enter simulated work, scripted trials or demonstrations as ordinary sessions. No adoption result is claimed here.
