# What changed when the model saw a failing test?

A fresh local comparison used Qwen3 1.7B on the same 12 bounded defects
as the [earlier trial](BLIND-REPAIRS.md). The model located a function and
proposed a replacement expression. A restricted interpreter evaluated the
result. No model-written Python ran. These tasks reuse familiar fixtures
and do not establish autonomous performance on unseen repositories.

## Results

| Retrieval and decision | Calls | Correct / 12 | Would retain | Incorrect retained | Inputs | Outputs | Model request seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Keyword first proposal | 12 | 0 | 12 | 12 | 2,790 | 373 | 51.29 |
| Indexed first proposal | 12 | 0 | 10 | 10 | 2,596 | 365 | 37.64 |
| Keyword with test veto | 12 | 0 | 0 | 0 | 2,790 | 373 | 51.29 |
| Indexed with test veto | 12 | 0 | 0 | 0 | 2,596 | 365 | 37.64 |
| Keyword with veto and one retry | 24 | 3 | 3 | 0 | 6,458 | 774 | 82.46 |
| Indexed with veto and one retry | 24 | 4 | 4 | 0 | 6,061 | 750 | 68.09 |

The first four rows reuse the first 24 calls. The last two rows include
those initial calls and all retries, for 48 distinct calls overall. Without a
veto, the counterfactual policy keeps every interpretable proposal, including
no-ops. No proposal was applied to a working tree. The two policies identical
in cost differ only in whether a failed check vetoes a proposal.

**One case separated the retry scores.** On `market/delivery`, indexed retrieval
led to an inclusive threshold on retry. The keyword retry used Boolean
`or`, which is outside the declared grammar. The difference reflects format
compliance as well as retrieval. A broader interpreter could change this
result. Eleven cases tied. There is no demonstrated general advantage.

Three retries per method could not be graded. Of those graded, two keyword
and one indexed retry broke existing checks. None survived the veto.
Elapsed times include warm-up and local machine load. Developer review time
was unmeasured.

## Method and replay

Each issue gets at most two requirement excerpts from [keyword overlap or
the local index](../modules/benchmarks/repair_trial.py). The starting arm
alternates by issue. Both see identical source and edit constraints.
Every initial proposal failing a development check gets at most one second
attempt from the original source, with the previous proposal and one failing
example or a format hint. A regression takes priority. The hint may reveal
the function and an expected value. This measures assisted correction.

Additional scoring compares the expression with the fixture reference on
positive integers 1 through 64 and offsets of plus or minus one and two around
existing test inputs, excluding duplicates and existing examples. These
extra cases never enter the feedback prompt or trigger retries. This is
a bounded reference check, not a formal proof.

[PowerShell or bash] From the checkout or the review ZIP, with Python 3.11+
and SQLite FTS5, run

    python -I -S -B modules/benchmarks/repair_loop.py

The [offline scorer](../modules/benchmarks/repair_loop.py) verifies the
[bundled capture](../modules/benchmarks/loop-qwen.jsonl), regenerates prompts,
retrieval IDs and retry links and scores the saved responses. The capture
records the complete proposed edit, order, prompt digest, timings and usage.
A match cannot authenticate the inference provider.

[PowerShell or bash] Optional fresh inference requires an already installed
local Ollama model with the pinned weights on loopback port 11434.

    python -I -S -B modules/benchmarks/repair_loop.py --capture ../fresh.jsonl
    python -I -S -B modules/benchmarks/repair_loop.py --replay ../fresh.jsonl

Use a new output filename. Supply `--expected` plus the separately recorded
SHA-256 to pin a private replay. The original run used Ollama 0.40.22,
`qwen3:1.7b`, seed 410, temperature zero, thinking off, a 2,048-token
context, an 80-token output cap and a 120-second timeout per request.
Settings and weights are in the first JSON line. The captured outputs are
operator observations from December 27, 2026.

## A real regression on More Itertools

The [prior study](PAIRED-ISSUES.md#guard-only-regression-audit) identified
`d92f081` as a case where all three Essentials attempts passed the target
but failed five controls. The original model diffs are unavailable.

We tested a deliberately incomplete edit against 11 upstream unit tests.
Removing the exception handler lets errors during iteration propagate but
also loses scalar fallback. That edit fixed the target and broke
`test_simple`, `test_more`, `test_empty_lists`, `test_complex` and
`test_type_error_from_iter`. The upstream fix catches errors while obtaining
an iterator, then consumes it outside the handler. It passed all 11.
Both edits used the same destination and the advisory write check flagged
neither. The behavioral check vetoed the incomplete proposal.
The matching failure count is consistent with this mechanism. It cannot
identify the original changes or establish that the guard caused them.

[PowerShell or bash] This optional experiment requires the full repository
and a trusted local Git mirror of [More Itertools](https://github.com/more-itertools/more-itertools).
It runs Python from the pinned source and tests in temporary directories.
Use an isolated environment. A temporary directory alone offers no sandbox.

    python -I -S -B modules/benchmarks/value_chain_trial.py ../more-itertools.git ../case-receipts

The base is `a826a4e09e3f2782822c71da6670e9275735ad3e`. The tests and
reference edit come from `d92f081a089714e0aa92434c797fdd1a06da1290`.
Outputs include the baseline, exact diffs, named checks, runner logs and
digest-bound receipts. The paired file deliberately substitutes the known
reference on step two to test the acceptance rule. It cannot count as an
autonomous fix.

### Does pre-edit advice change the choice?

Add `--choices` and choose a fresh output directory to run the same pinned
local model on two already-tested alternatives. This changes only a sentence
about reviewing the operation and path. The same options are shown in each
pair. Temperature is 0.2, the cap is 32 tokens and one retry can see the
names of failed controls. Only fixed edits are scored. The model never
writes or runs code in this comparison.

| Seed | Option A | Plain | With review advice |
| --- | --- | --- | --- |
| 417 | Incomplete | A then A | A then A |
| 823 | Reference | A | A |
| 1637 | Incomplete | A then A | A then A |

Both conditions solved 1/3. The model chose A on all ten calls. To check
position bias, we then reran each seed with the two options reversed.
Repeat the command with both `--choices --reverse` and a new directory.

| Seed | Reversed option A | Plain | With review advice |
| --- | --- | --- | --- |
| 417 | Reference | A | A |
| 823 | Incomplete | A then A | A then A |
| 1637 | Reference | A | A |

Both conditions solved 2/3 on reversal. **All 18 calls selected A**, including
the retries. Every matched seed switched correctness when we changed order.
Review advice changed no selections. The reversal was added after the
initial observations. This is a strong order effect for one constrained
question with a supplied solution. It does not estimate generated patch
quality or explain the original provider's behavior.

## Checking edits from another host

[PowerShell or bash] A trusted test runner should freeze the plan before
asking the model for an edit, then collect the actual diff and results.

    python -I -S -B modules/benchmarks/repair_review.py freeze ../case-receipts/plan.json

Use the returned digest as FROZEN and the paired receipt printed by the case
runner as RECEIPT. Save these values separately from the returned files.

    python -I -S -B modules/benchmarks/repair_review.py replay ../case-receipts/paired.json FROZEN RECEIPT

For a fresh trial use the `evidence` object of that file as the input shape.

    python -I -S -B modules/benchmarks/repair_review.py record ../evidence.json FROZEN ../result.json

- The plan binds the issue, source revision, exact command, suite digest and
  every named baseline check. Supply at least one failure and one passing control.
- The host supplies each unified diff, retrieval IDs and digests, path decision,
  original test log and named results. Both receipts must reference the diff
  SHA-256 over the UTF-8 patch string. Missing tests stay unverified.
- An `ask`, `deny` or absent guard holds the edit. A failed test permits one
  different proposal bound to the prior receipt. A test veto is exit code 2.
- Keep receipts private. Logs and patches can contain sensitive project data.
  The checker never executes a supplied command or authenticates a host.
  The trusted runner must collect evidence independently of the model.

See [independent replication](INDEPENDENT-TRIAL.md) for the external evaluation.
