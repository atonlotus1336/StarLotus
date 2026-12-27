# Paired repair studies

**Keyword search and Essentials each solved seven of 30 issues at least
once.** Across three seeds, keyword produced two more passing repairs.
Essentials used less input and generated more output. Neither this sample
nor the smaller follow-up establishes a general accuracy advantage.

## Thirty upstream issues

The operator selected ten changes from Packaging, eleven from Click and
nine from More Itertools. Each upstream fix changed one implementation file.
The model could search and edit any Python file in the package. Across the
30 revisions, 93 target checks failed on the original code and 16,296
controls passed. Some controls recur in different revisions.

| Configuration | Passed | Issues solved | Regressions / tested edits | Used lookup | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 13/90 | 6/30 | 5/45 | 90/90 | 390,164 | 20,473 |
| Keyword | 18/90 | 7/30 | 12/57 | 90/90 | 734,033 | 25,553 |
| Guard only | 13/90 | 6/30 | 10/47 | 90/90 | 395,757 | 19,729 |
| Essentials | 16/90 | 7/30 | 16/63 | 88/90 | 626,914 | 30,273 |
| Essentials plus Level 3 | 13/90 | 6/30 | 12/61 | 84/90 | 640,489 | 33,767 |

Matched by issue and seed, Essentials beat keyword twice, lost four times
and tied 84 times. The pass-rate difference was −2.22 percentage points.
A descriptive 95% bootstrap interval ranged from −8.89 to +3.33 points.
We resampled whole issues with their three seeds 10,000 times using random
seed 905. The interval cannot account for issue selection or model drift.

Compared with keyword, Essentials used 14.6% fewer input tokens and 18.5%
more output tokens. More of its proposals reached the test runner. A
regression means at least one previously passing control failed. Proposals
that never reached testing have unknown regression status. The guard checks
proposed operations and paths. Keep behavioral tests in the acceptance step.

## Five multi-file reference fixes

After the primary study started, the operator selected five more changes
from Packaging and Click. Four upstream fixes touched two implementation
files and one touched three. This separate set had 88 failing targets and
13,203 passing controls.

| Configuration | Passed | Issues solved | Regressions / tested edits | Used lookup | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 0/15 | 0/5 | 0/7 | 15/15 | 57,451 | 2,727 |
| Keyword | 0/15 | 0/5 | 2/9 | 15/15 | 109,222 | 4,295 |
| Guard only | 0/15 | 0/5 | 0/7 | 15/15 | 58,568 | 2,869 |
| Essentials | 0/15 | 0/5 | 0/12 | 15/15 | 104,072 | 4,687 |
| Essentials plus Level 3 | 2/15 | 1/5 | 0/12 | 15/15 | 125,658 | 4,679 |

Both successes concerned the [same Click progress bar issue](https://github.com/pallets/click/commit/1472e3d697215039f499cb0b51d8bea6a9aa3144).
Each proposal changed one file. Only one tested proposal across the five
configurations edited multiple files, and it failed. This leaves coordinated
multi-file repair unproven.

## How the 525 attempts were scored

For each set, the operator froze the symptoms, source revisions, tests and
schedule before requesting answers. The operator knew the upstream changes.
The model received the issue description and package file list. The target
location, solution, tests and grading feedback were withheld. Some symptoms
name an API. Prior training exposure is unknown. No outside evaluator chose
these cases.

GPT-OSS 120B ran through Ollama at temperature 0.2 with low reasoning effort
and requested seeds 417, 823 and 1637. Configuration order rotated. Each
fresh attempt allowed three calls, two lookup rounds and up to four fulfilled
literal searches. Each call had a 2,300-token output cap and 150-second
timeout. Lookup counts include requests with no match. Token totals include
all calls. Requested seeds cannot guarantee identical hosted responses.

- Stock received no automatic excerpts. Guard only added a pre-edit check.
- Keyword added the three windows with the most distinct shared words.
- Essentials retrieved up to three windows with MARM BM25 using the first
  30 issue words and checked edits with the guard. Level 3 added the generic
  guidance preset. Both retrieval methods used excerpts of up to 50 lines
  and 2,800 characters starting every 40 lines.

The runner accepted up to twelve replacements with unique source anchors.
Tests ran on disposable copies in isolated Linux environments with no network
access. Each reference fix passed the selected tests. The runner used affected
upstream test modules, narrowed to affected classes and a control class for
More Itertools after unrelated failures in its broader module. Coverage
therefore varies by issue. Success required fixing every target and keeping
all controls green. Missing answers, invalid edits and restricted operations
counted as failures. One keyword proposal introduced a new import and the
runner declined to execute it under the rule shared by all configurations.

## Recalculate the tables offline

[PowerShell or bash] From the full checkout, run this with Python 3.11 or newer.

    python -I -S -B modules/benchmarks/issue_audit.py --study

The [attempt records](../modules/benchmarks/issue_runs.json) include the
symptoms, original and fixed revisions, selected tests, check counts and
SHA-256 receipt digests encoded in Base64. The column list describes each row. A null test count
means no result. The audit checks the pairings and reconstructs the tables
without running generated code. It cannot authenticate the provider,
recreate the original patches or certify an independent replication.
See [local verification and limitations](EVIDENCE.md#local-verification-on-december-26-2026).

## Earlier Click pilot

**No complete repair in eight attempts.** A larger model still missed the
interaction between environment fallback and argument parsing. This pilot
compares four configurations on two tasks in the same Click checkout.
The small sample and shared code path rule out a general ranking.

| Configuration | Passed | Scored without a runner error | Regressions observed | Used the optional tool | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|
| Stock | 0/2 | 1/2 | 0/1 | 1/2 | 6,001 | 1,670 |
| Keyword | 0/2 | 2/2 | 0/2 | 2/2 | 12,570 | 1,685 |
| Essentials | 0/2 | 1/2 | 0/1 | 2/2 | 9,726 | 1,285 |
| Essentials plus Level 3 | 0/2 | 1/2 | 0/1 | 2/2 | 11,062 | 1,253 |

Stock encountered a test error on the first task. Essentials and Level 3
returned no patch on that task. These attempts stay in the denominator and
their regression status is unknown. Keyword fixed none of the four target
checks on the first task. On the second, all four proposals solved the
bounded case and missed the variadic case. All five scored edits preserved
the nine passing checks. A reference edit in each of two source files
could satisfy the targets and all nine regression checks for each task.

## What the model saw

The base was [Click before PR 1604](https://github.com/pallets/click/tree/6271cee2e8b2cf9a392377271bc9ed8345ce77c8).
The first task covers [an upstream issue](https://github.com/pallets/click/pull/1604)
with additional precedence checks. The second is a new request for a
`csv:` prefix on environment values. The model received neither a reference
patch nor the tests. Both tasks were held out of the previous StarLotus
studies. Public Click code may have been in model training. The CSV task
is a constructed feature request, not a second upstream bug.

The [frozen record](../modules/benchmarks/click-pilot.json) lists the prompts'
task text, 18 shared candidate methods, schedule and observations. Source
excerpts were limited to 1,800 characters per method. All configurations
could request a method by name during the first response. The tool returned
the listed excerpt or an unavailable result. The tool column counts attempts
that requested a read, regardless of whether the name resolved. It measures
neither successful retrieval nor spontaneous use of MCP.

- Stock received the common excerpts only.
- Keyword also received the top three of 411 method excerpts by distinct
  lowercase word overlap, with ties settled in source order.
- Essentials added the top three MARM BM25 matches for the first 30 words
  and checked applicable edit proposals with the shipped command guard.
- Level 3 added the existing generic seven-pack guidance block to Essentials.

The model was GPT-OSS 120B through an existing Ollama subscription, with low
reasoning effort, temperature 0, requested seed 417 and a 2,600-token
generation limit per call. Each configuration started a new conversation.
The second task reversed the first task's arm order. A tool request allowed
one follow-up. Token totals include both calls when applicable.

## Acceptance and replay

Each attempt proposed JSON edits with a filename, unique old text and
replacement text. The operator inspected proposals before executing tests
in disposable copies. Invalid replies, failed guards, missing anchors and
runner errors count as unsuccessful. Each target must pass with every
previously passing check preserved. The [fixture checks](../modules/benchmarks/click_checks.py)
exercise a trusted checkout and execute its Python code. Do not use this
command on an unreviewed patch.

[PowerShell or bash]

    python -I -S -B modules/benchmarks/click_checks.py ../trusted-click/src
    python -I -S -B modules/benchmarks/issue_audit.py

The first command prints individual checks for a trusted source directory.
The second recomputes counts and validates the recorded pairings without
loading Click or contacting a provider. It cannot authenticate the original
model calls or regenerate the edits.

## Two upstream changes

**Each configuration solved one of two issues.** GPT-OSS 120B produced a
working two-file edit for [Packaging #1328](https://github.com/pypa/packaging/pull/1328)
in every condition. None solved [Click #1987](https://github.com/pallets/click/pull/1987).
These are separate from the Click tasks above.

| Configuration | Solved | Regressions / scored attempts | Lookup hits / calls | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|
| Stock | 1/2 | 0/1 | 6/6 | 18,208 | 1,176 |
| Keyword | 1/2 | 0/1 | 5/6 | 22,042 | 1,605 |
| Essentials | 1/2 | 0/1 | 5/6 | 16,507 | 1,083 |
| Essentials plus Level 3 | 1/2 | 0/2 | 4/4 | 19,327 | 1,281 |

The Packaging task required two exception classes to round-trip through
pickle. Four tests failed on the parent and passed on each proposal. The
Click task concerned consistent help indentation and custom decorators.
Six tests failed on the parent. Level 3 submitted unchanged code and
failed all six. The other three configurations recorded no final edit
within the tool budget. Their regression status is unknown. Each base
passed five controls. Both upstream fixes passed all targets and controls.

The operator chose two public changes touching two source files each,
wrote the symptoms after inspecting the changes, then froze the checks.
The model received no diff, target locations or tests. Training exposure
is unknown. This is a small operator-run pilot with one attempt per pair.
It cannot establish general coding lift or expected token savings.

All eight attempts used the same literal lookup tool across the full
package (22 Python files in Packaging, 16 in Click). A hit means matching
text was returned. Each fresh session had three tool rounds, up to six
fulfilled queries and a final answer opportunity. Each request used low
reasoning effort, temperature zero, requested seed 417, a 3,000-token
output cap and a 180-second timeout. Packaging ran in table order,
Click in reverse. No repair retries were allowed.

Stock started with the issue and file list. Keyword added three source
windows by distinct lowercase word overlap. Essentials used MARM BM25 on
the first 30 words and checked submitted edits with the command guard.
Level 3 added the same guidance as above. Source windows used 55 lines
at a 45-line stride. Lookup was optional and requested in every attempt.
All submitted edits were inspected before running tests in temporary copies.

### Check the upstream pilot

The [observations](../modules/benchmarks/two-repos.json) include the base
and reference revisions in that order, issue texts, call usage, lookups,
insertions and individual checks. The runner and check digests identify
the original local scripts. The [readable checks](../modules/benchmarks/two_repo_checks.py)
run on a trusted source tree. They execute its Python code. Review any
changes before use and keep tests isolated.

[PowerShell or bash] In a disposable checkout at the listed revision, point
the corresponding command at the parent of the package directory.

    python -I -S -B modules/benchmarks/two_repo_checks.py ../packaging/src packaging
    python -I -S -B modules/benchmarks/two_repo_checks.py ../click/src click

To reproduce a proposal, start from a fresh base. Read each listed file
inside the package as UTF-8 with LF newlines. Verify its SHA-256 against
`before`, then insert `insert` at the zero-based character `offset`. The
empty insertion leaves Click unchanged. Compare the printed booleans
with the recorded checks. Missing submissions have no test result. These
records cannot authenticate model identity or reproduce provider timing.


## Independent follow-up

Freeze issue IDs, base commits, test bundles, per-arm budgets, allowed tools
and model settings before evaluation. Have an outside evaluator select at least 30 new
issues across at least three repositories, covering unrelated subsystems.
Reject overlaps with tuning data and earlier study tasks. Require a failing
target on the base and passing reference and regression suites. Withhold
locations, solutions and tests. Start each arm from the same clean checkout
and issue text, with equal read, edit and test capabilities. Rotate arm order
and repeat with three fixed seeds. Keep an isolated runner outside the
assistant's write scope.

Publish every attempt, including missing responses and timeouts. Pair by
repository, issue and seed. Report passing repairs, newly failing tests,
invalid edits, calls attempted and fulfilled, total input and output tokens,
wall time and paired wins and losses. Separate retrieval from the guard
effect in an additional guard-only control. Estimate uncertainty across
issues before claiming an advantage. Report how many successful patches
actually changed multiple files. See the [independent trial](INDEPENDENT-TRIAL.md).

## Guard-only regression audit

Match the primary study on issue and seed before comparing controls.
The same audit command prints this table as `stock_rows_guard_columns` and
lists discordant cases under `guard_only_breaks`. Clean means the controls
passed, even if the targeted repair failed. Unknown means no test outcome.

| Stock outcome | Guard clean | Guard broke a control | Guard unknown |
| --- | ---: | ---: | ---: |
| Clean | 27 | 5 | 8 |
| Broke a control | 1 | 2 | 2 |
| Unknown | 9 | 3 | 33 |

Both edits reached tests in 35 of 90 pairs. Five broke controls only with
guard guidance, one only with stock and two with both. The five cases are
`5b583e3` (417), `1a4d8c1b` (1637), `1ea82a7` (417) and `d92f081`
(417 and 823). In the separate multi-file cohort only four pairs were
jointly tested, all clean. The table preserves all 55 incomplete primary
pairs. Counting untested edits as clean would distort this comparison.

These observations warrant caution about adding guidance to coding prompts.
They cannot identify which edit or instruction caused a regression. The
published receipts lack full edits and per-control logs. A prospective rerun
must preserve both, separately vary the prompt and host intervention, and
report every attempt. Keep command review separate from patch-quality claims.

## Separating target fixes from safe repairs

The offline auditor now reports `target_complete` for every configuration.
In the primary study both keyword and Essentials fixed all target checks in
19/90 attempts. One keyword attempt and three Essentials attempts then
failed controls. All three Essentials losses were on `d92f081`, one per
seed. At seed 1637 all five arms fixed the target and broke five controls.
The arms did not solve identical sets of cases. See the [controlled
reproduction](REPAIR-LOOP.md#a-real-regression-on-more-itertools).
