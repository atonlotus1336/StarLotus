# Prospective multilingual repair study

Use this procedure for a new prospective study. It is separate from the [historical comparisons](REPAIR-RESULTS.md). The earlier multilingual design tested the full configuration. This protocol designates **conditional retry versus keyword** as primary and adds a keyword arm with the same retry rule. These choices must precede recruitment. A protocol digest records local commitments. It does not authenticate a reviewer, lock hosted model weights or prove that a case is absent from all training data.

## What qualifies

Use 60 public issues in each of five categories. The pinned runtimes cover Python, JavaScript modules, Go, Rust and C#. The JavaScript/TypeScript label denotes the JavaScript runtime only. Every case needs a single dependency-free source extract. Repository navigation, TypeScript compilation, package builds and multi-file changes are outside this design.

Select the first eligible issues by UTC opening time within each language. Break ties by canonical issue URL. Search public repositories for issues labelled bug. Language in search results is only a hint. Retain the search snapshots and record exclusions with reasons. Exclude reports opened at or before the frozen timestamp, previously exposed issues or revisions, sensitive material and any extract whose behavior cannot be independently checked. Require a linked, merged upstream fix, the original unedited issue text or an archived opening version and independent review of the source, licensing, tests and equivalence. Never treat a closed issue, an automated suggestion or a repository label as approval. Resolve earlier pending cases before accepting later ones.

## Freeze before looking at candidate issues

Start with a trusted JSON exposure array as described in the [extract workflow](REPAIR-WORKFLOW.md#reviewed-extracts). Include all known earlier changes with their fix commits. Use a new private directory and store the resulting digest separately. Use the same checkout, Python runtime and pinned images throughout.

[WSL/bash]

```bash
python3 -I -S -B modules/benchmarks/prospective.py ../study --initialize ../exposures.json
python3 -I -S -B modules/benchmarks/prospective.py ../study --digest "$DIGEST"
python3 -I -S -B modules/benchmarks/prospective_intake.py ../study --digest "$DIGEST"
```

Set `DIGEST` to the printed value. The third command queries public GitHub issue metadata. It saves dated screening snapshots without issue bodies and does not enroll anyone or run code. Search indexes can change or lag. Repeat the screen before closing. Keep prior snapshots. A failed or incomplete search cannot establish an empty population.

## Review and lock

Use [the required packet format](REPAIR-WORKFLOW.md#reviewed-extracts) and [intake fields](../modules/benchmarks/issue_intake.py). Add `fix_url`, `fix_author`, `independent_review`, `approved_public` and `review_sha256` to each accepted row. The two flags must be true. The reviewer must be distinct from the fix author. Store the review in `cases/<fix>.review.json` with matching fix, base, reviewer, fix and issue URLs, original issue digest, grading digest, inputs digest and a nonempty `evidence` reference. Verify the review outside this tool. Store no confidential notes.

Record exclusions in `exclusions.json` and accepted records in `issues.json`. Make a separate `closure.json` containing `closed_at` as an offset-aware timestamp, `protocol` as the original digest, and `roster` and `exclusions` as [canonical JSON digests](../modules/benchmarks/autonomous_study.py) of the two lists. Use the same digest function for the review. The closure cannot change the protocol.

[WSL/bash] Validate the locked inputs first. Only the second command starts isolated execution and hosted requests for approved public code.

```bash
python3 -B -I -S modules/benchmarks/prospective.py ../study --digest "$DIGEST" --output ../run
python3 -B -I -S modules/benchmarks/prospective.py ../study --digest "$DIGEST" --output ../run --public-source-approved
```

Use one writer. Each extract must reproduce a failing target and passing control, then both must pass on the reference. A separate visible test must pass on the base and reference. Only visible checks inform retry. The runner records the selected patch digest before grading. Do not revise criteria after inspecting outcomes.

## Analysis

The six controls from the earlier study and two conditional arms yield 7,200 policy outcomes for 300 issues across three model families. Conditional arms reuse the first response of their paired baseline and request at most one correction when parsing or the visible check fails. The same decision rule is used across languages with the multilingual parser and tests. This is an adaptation of the published Python retry policy. The two conditional arms have no access to hidden grading outcomes during selection. Shared responses count toward per-arm token totals and must not be billed twice in aggregate. Conditional elapsed time excludes generation of the shared first response.

Keep every scheduled attempt in the success denominator, including withheld and failed proposals. Compare observed regressions per scheduled attempt alongside submission counts and unknown outcomes. Invalid replies are proposals rejected by the parser. Use 5,000 whole-issue bootstrap resamples to keep the three model observations together. The primary criteria require at least ten percentage points and 20% relative improvement, a positive lower 95% bound, a positive difference on every model, fewer than 5% invalid replies and an observed regression increase of at most two points. Report the matched keyword retry and original Essentials comparisons separately. No claim of independent reproduction follows from a local run.