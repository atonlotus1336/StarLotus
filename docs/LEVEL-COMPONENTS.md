# Which parts helped on ten small coding tasks?

**Leave the new combination optional.** Indexed notes passed 19 of 40 cases. Combining guidance, budgeting, reply style, source context, calibration and a checked retry passed 17 with 64 requests and about three times the input. The best choice varied with the run. [Try individual controls](LOCAL-MODELS.md#opt-in-skills).

## Results

Each cell A?D counts correct final answers out of ten. A and B used the same Qwen3 1.7B weights on different machines. C used Gemma 3 4B and D used Mistral 7B Instruct on the second machine. Four runs repeat ten distinct tasks. A withheld proposal counts as a miss. The token columns sum all requests in the row and exclude calibration.

| Condition | A | B | C | D | Correct / 40 | Withheld | Calls | Input | Output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Task alone | 1 | 0 | 1 | 1 | 3 | 0 | 40 | 4,994 | 616 |
| Keyword notes | 4 | 0 | 5 | 7 | 16 | 0 | 40 | 7,134 | 657 |
| Indexed notes | 5 | 1 | 6 | 7 | 19 | 0 | 40 | 7,058 | 639 |
| Budget | 3 | 1 | 5 | 6 | 15 | 0 | 40 | 6,299 | 667 |
| Communication | 4 | 0 | 4 | 6 | 14 | 0 | 40 | 8,458 | 624 |
| Skills | 5 | 1 | 4 | 7 | 17 | 0 | 40 | 8,942 | 637 |
| Calibrated skills | 3 | 1 | 5 | 8 | 17 | 0 | 40 | 8,634 | 621 |
| Source context | 5 | 1 | 4 | 5 | 15 | 0 | 40 | 10,336 | 609 |
| Validation | 5 | 1 | 5 | 4 | 15 | 15 | 40 | 7,058 | 663 |
| Generic retry | 5 | 1 | 6 | 5 | 17 | 13 | 54 | 9,949 | 838 |
| Diagnostic retry | 6 | 1 | 6 | 6 | 19 | 11 | 54 | 10,202 | 834 |
| Combined | 2 | 2 | 5 | 8 | 17 | 17 | 64 | 21,763 | 913 |

## How to interpret the comparison

- **Budget** removed a deliberate repeated passage. This saved 10.8% of indexed input on this stress test. A hard limit protected every condition. Savings depend on actual duplication.
- **Communication** attached the existing register and safety reminder. This tests interference with structured output. It cannot tell us whether readers prefer the prose.
- **Skills** added the selected card and relevant procedures. Compare calibrated skills against skills alone. Independent probe decisions saved 308 input tokens in total with the same number correct. All four models missed the regression probe. The host still requires review controls.
- **Source context** added the current Python definition to indexed notes at levels 3?5. The first four tasks were ineligible. The notes already included the rule, so this measures extra source context on a small fixture with redundant evidence.
- **Validation** used a visible counterexample and the restricted syntax checker. To isolate withholding without generation differences, replay also applies this gate to the exact 40 indexed first replies. It withheld 15, retained all 19 correct answers and still accepted six wrong answers.
- **Diagnostic retry** provided a syntax hint or the failed input. Compare against generic retry with the same permission to try once more. Each used 54 calls. Both had fresh first replies, so a two-answer difference cannot establish causation. The combined arm used the same diagnostic rule on all ten exercises. A production host enables a correction only for Review or Coordination.

## Method and limits

The [ten cases](../modules/benchmarks/level_cases.json) are authored, single-expression Python exercises, two per automatic level. Each broken expression fails its visible input. The reference passes the entire grid. The model sees a problem, parameter types and the broken expression. It never sees the reference solution or full grid. The [restricted interpreter](../modules/benchmarks/tasks.py) checks exact types and values without executing generated Python. These tasks do not measure multi-file coordination, ordinary coding, general model quality or user adoption.

For each task we rotated twelve conditions, using separate local requests with a 4,096-token window, at most 96 output tokens per call, temperature zero and seed 317. The indexed control selects up to two rules by local search. Keyword uses distinct word overlap. We repeat the first hit to simulate overlap between context sources. Single-component rows change the indexed control except where specified above. The pilot used 480 task outcomes, 532 task requests and 20 separate calibration exercises. An initial Gemma load timed out before scoring. A local warm-up preceded the completed Gemma and Mistral runs. No hosted model was used.

A used Ollama 0.40.22 and the others used 0.40.26. Measurements include model and machine variation. The sample is small, repeated, development-only and from one operator. A successful check does not establish a useful code change. See the separate [repository decision study](DECISION-RESULTS.md).

## Reproduce the counts

[Either] From the full checkout, replay [recorded responses](LEVEL-COMPONENTS.jsonl) without a model or network.

    python -IBS modules/benchmarks/level_components.py

The [runner](../modules/benchmarks/level_components.py) verifies the published digest, rebuilds the indexes and prompts, checks order, retry conditions and prompt hashes, then grades each response again. It cannot authenticate model calls, token usage, timings or the calibration answers. A fresh run can differ.

[Either] For a new run, choose an installed local Ollama tag and an unused output path. This sends the fixed exercises and sample code to loopback. Review the result before sharing it.

    python -IBS modules/benchmarks/level_components.py --record ../local-components.jsonl --model qwen3:1.7b
    python -IBS modules/benchmarks/level_components.py --verify ../local-components.jsonl
