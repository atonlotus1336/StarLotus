# Check a repair against the same tests

Use the full StarLotus checkout for these tools. The [example selector](AUTOMATIC-CONTEXT.md#find-a-behavior-to-test) retrieves possible requirements. Only the project's actual tests decide whether a proposed edit passes.

1. Choose a target failure and at least one passing regression check. Freeze the test files, inputs, dependency versions and runner settings independently of the code being edited. Record the SHA-256 of that test bundle.
2. Run the tests on the original source. Keep each test's stable ID and outcome. A missing test, runner error or skipped check invalidates the comparison.
3. Give the assistant the issue and relevant public behavior examples. Keep acceptance tests outside its editable workspace. Review the proposed changes before executing them in an isolated test environment.
4. Run the same tests on the proposal. Use a trusted runner or reviewer to create the receipts. Keep the original logs and source revisions for inspection.

## Six upstream bugs

In a local trial on December 26, 2026, adding behavior examples did not improve
repairs over source alone. Each model tried each condition once on six bugs in
the Python library more-itertools. The table counts attempts that passed all
checks in the relevant upstream test class.

| Context | Mistral 7B Instruct | Cogito 8B | Total | Invalid edits included in denominator |
| --- | ---: | ---: | ---: | ---: |
| Source alone | 1/6 | 2/6 | 3/12 | 2 |
| Keyword | 0/6 | 1/6 | 1/12 | 4 |
| Behavior examples | 1/6 | 1/6 | 2/12 | 4 |

**One correct answer was lost.** Cogito originally checked whether a validator
was missing. With either set of notes it discarded a valid callable that
evaluated to false, even though a retrieved example described that exact case.
The trial cannot identify which part of the prompt caused the change.

**The apparent gain over keyword came from an empty lookup.** For
`seekable.seek`, the behavior selector supplied no example. Mistral gave
the same answer as it did with source alone. Both attempts passed the original
18 checks, but a [follow-up](../modules/benchmarks/partial-cache.json) exposed
a regression. Read two items from a seekable iterator over 0 through 7,
seek to position 3, then read the next item. Both edits gave 2. The original
implementation and upstream fix gave 3. This exploratory check leaves two
source-only successes, one keyword success and one behavior success.

### How the trial worked

Use the first parent of each upstream fix as the base and the test class
from the fix as the frozen suite. Across the six classes, seven checks failed
on the bases and 54 passed. The upstream fixes passed all 61 checks.

| Upstream fix | Test class | Checks |
| --- | --- | ---: |
| [replace](https://github.com/more-itertools/more-itertools/commit/af341af7fd98bd77246930eed7260ee64f83201e) | ReplaceTests | 10 |
| [all_unique](https://github.com/more-itertools/more-itertools/commit/71e070b35d8c136484e91189719c2a4eccd36fc3) | AllUniqueTests | 6 |
| [bucket.__init__](https://github.com/more-itertools/more-itertools/commit/67fcf640477c78605580f5ee703a54c73c1e7a8a) | BucketTests | 10 |
| [sliced](https://github.com/more-itertools/more-itertools/commit/958990e22c4ab6daf434d89cf2b86d7a4a7a9e3c) | SlicedTests | 6 |
| [interleave_evenly](https://github.com/more-itertools/more-itertools/commit/f51a53bfd2fe9504063a33ef5f4a73e30d82d0e2) | InterleaveEvenlyTests | 11 |
| [seekable.seek](https://github.com/more-itertools/more-itertools/commit/9cb9bf106364ece6ec66890398dc82a723c850de) | SeekableTest | 18 |

Each request supplied a symptom and the numbered original function without
its docstring. The model chose one line and an edit. It could not see the
tests or upstream fix. The evaluator wrote twelve notes using the cases.
Keyword lookup ranked the notes by word overlap. Behavior lookup used
`[behavior]`. The two methods returned identical prompts for four bugs.
Order rotated by issue. Each fresh chat used temperature zero, seed 341, at
most 100 output tokens and a 120-second deadline. No retries were allowed.

Ten invalid proposals counted as unsuccessful. For the other 26, the runner
matched syntax trees to reviewed edits and tested those reconstructions.
The evaluator added some transformations after seeing the responses. This
limits how far the result generalizes. The trial measured single edits in
known functions. It leaves repository navigation, developer review time
and performance on other projects open.

### Check the totals

[PowerShell or bash] Run from the full checkout.

    python -I -S -B modules/benchmarks/decisions.py modules/benchmarks/mistral-receipts.json
    python -I -S -B modules/benchmarks/decisions.py modules/benchmarks/cogito-receipts.json

These commands recompute the original scores, paired gains and losses from
the recorded test outcomes. They do not run the models or execute patches.
The follow-up is separate so it cannot change the original scores.

## One proposal

Save the following shape as a UTF-8 JSON file, replacing the synthetic values with observed evidence. This example rejects an edit that fixes the target but breaks another behavior.

```json
{
  "before": {
    "suite": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "checks": {"sample_variance": "fail", "population_variance": "pass"}
  },
  "after": {
    "suite": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "checks": {"sample_variance": "pass", "population_variance": "fail"}
  }
}
```

[PowerShell or bash] Run from the full checkout.

    python -B modules/benchmarks/decisions.py ../proposal.json

Expect exit 1 with population_variance listed under regressions. Setting the after-result for that test to pass in the synthetic example gives exit 0. Malformed or incomparable data produces exit 2. A receipt can only establish what the recorded checks show. The auditor does not authenticate a runner or prevent falsified logs.

## Compare retrieval modes

Supply a JSON array of trials, one model per file. Use one row per distinct issue. Each row needs these fields.

| Field | Meaning |
| --- | --- |
| issue | Unique issue identifier |
| base | Full 40- or 64-character lowercase source digest |
| model | Same model and version throughout |
| before | Common baseline receipt from the example above |
| arms | Object with source, keyword and behavior keys, each containing the corresponding after receipt or null |

Source gets the issue and original code only. Keyword and behavior should use the same document pool. Rotate order, use fresh sessions and fix budgets before the run. Record missing proposals, timeouts, policy refusals and invalid edits as null. The summary counts them as unverified and unsuccessful. A tie includes cases where both methods failed. Trial summary exit 0 indicates a readable comparison, regardless of performance.

    python -B modules/benchmarks/decisions.py ../comparison.json

Inspect gained and lost issues alongside totals. A behavior note that increases search accuracy can still lower coding accuracy. Check whether it describes the actual input, covers a relevant caller or conflicts with the current source. Do not enable this mode by default on retrieval quality alone.

The [paired trial ledger](EVIDENCE.md#collect-a-matched-comparison) separately checks budgets, profile reuse and order. Keep both records when running a live client trial.
