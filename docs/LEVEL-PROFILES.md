# How did the shorter profiles perform?

**The shorter profiles used 12.7% fewer total tokens on these exercises.** They passed 73 of 200 coding attempts and 30 of 40 formatting checks. Shared passed 68 and 24 respectively. The revised profiles are now the default for task requests. The shared policy remains the benchmark control. Both Qwen runs improved on code, while Gemma and Mistral lost ground.

## Current comparison

Each cell shows the shared policy first and the [revised profiles](LOCAL-MODELS.md#compare-the-five-levels) second. Code scores are out of 40 per level and format scores are out of eight. Usage includes both kinds of task. Capped replies count as failures.

| Level | Code | Format | Input tokens | Output tokens | Capped |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Focus | 16 → 16 | 1 → 4 | 9,461 → 8,623 | 1,454 → 766 | 1 → 1 |
| 2 Validation | 18 → 16 | 5 → 7 | 9,679 → 9,205 | 1,327 → 822 | 1 → 0 |
| 3 Retrieval | 12 → 13 | 7 → 5 | 16,011 → 14,699 | 1,919 → 1,117 | 1 → 2 |
| 4 Review | 11 → 13 | 7 → 8 | 16,424 → 15,312 | 2,521 → 1,029 | 1 → 0 |
| 5 Coordination | 11 → 15 | 4 → 6 | 17,290 → 16,123 | 3,601 → 1,881 | 3 → 1 |
| Total | 68 → 73 | 24 → 30 | 68,865 → 63,962 | 10,822 → 5,615 | 7 → 4 |

Across 240 requests per policy, total usage fell from 79,687 to 69,577 tokens. Output fell 48.1%. Most savings came from reports (7,537 to 2,591 output tokens). Coding output fell from 3,285 to 3,024. The profiles recovered 18 coding misses and lost 13 formerly correct answers. Coordination gained four correct coding answers. Validation lost two despite better formatting, and Retrieval lost two formatting checks.

| Local model | Code / 50 | Format / 10 | Output tokens |
| --- | ---: | ---: | ---: |
| Qwen3 1.7B, system A | 14 → 21 | 7 → 9 | 1,553 → 952 |
| Qwen3 1.7B, system B | 1 → 3 | 5 → 6 | 2,576 → 840 |
| Gemma 3 4B, system B | 18 → 17 | 6 → 10 | 2,874 → 1,300 |
| Mistral 7B Instruct, system B | 35 → 32 | 6 → 5 | 3,819 → 2,523 |

Qwen used the same weights on both systems with different Ollama versions (0.40.22 and 0.40.26). The systems differed in other ways, so these runs cannot explain why scores differ.

## Method and limits

The [runner](../modules/benchmarks/level_profiles.py) crosses ten [Python expression exercises](../modules/benchmarks/level_cases.json) with all five fixed levels. Each level adds two short reporting tasks. Each of four runs makes 120 local requests. Within each pair, the task, model, evidence sources and enabled components match. Policy order alternates within levels and reverses for the second and fourth runs. We used temperature zero, seed 317 and no calibration or retries.

The shared policy reserves 512 reply tokens. Profiles change the reserve, task card, guidance cap and default wording together. Brief reports use a short instruction in place of optional coding procedures. The generator uses the selected reply reserve as its ceiling. The synthetic host budgets 768 occupied tokens in a 4,096-token window and estimates guidance by UTF-8 bytes. Usage counts come from the local runtime.

The evaluator checks exact types and values across each input grid using a restricted expression reader. It never executes model code. Format checks look for exact text, a single line or ordered identifiers. An answer can repeat a prompt or invent details and still pass an identifier check. Incomplete generations fail both scoring rules. The recorded text is untrusted model output.

We tuned on these exercises. Each score counts repeated attempts by one operator. The experiment cannot isolate the effect of individual changes or predict repair performance on new repositories. Although all 240 control prompt hashes match the original study, 76 raw shared replies changed. Compare arms within the same run.

## Development history

An initial refinement shortened budgets and instructions. On 480 fresh requests the shared and revised arms scored 70 and 75 on code, 25 and 15 on format, and had 7 and 18 capped replies. The revised arm used 9,952 output tokens against 10,321 for shared. The format regression prompted a second full run with shorter instructions for reports. Only summary counts are included for the intermediate attempt.

The [original capture](LEVEL-PROFILES.jsonl) predates both refinements. The earlier profiles scored 67/200 on code and 23/40 on format.

| Level | Code | Format | Input tokens | Output tokens | Capped |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Focus | 15 → 15 | 1 → 1 | 9,461 → 9,211 | 1,490 → 774 | 1 → 1 |
| 2 Validation | 18 → 17 | 5 → 2 | 9,679 → 9,607 | 850 → 1,228 | 0 → 0 |
| 3 Retrieval | 11 → 12 | 8 → 7 | 16,011 → 16,023 | 1,778 → 1,865 | 0 → 1 |
| 4 Review | 10 → 11 | 7 → 6 | 16,424 → 16,412 | 2,408 → 4,167 | 1 → 2 |
| 5 Coordination | 13 → 12 | 5 → 7 | 17,290 → 17,246 | 3,171 → 3,688 | 3 → 0 |
| Total | 67 → 67 | 26 → 23 | 68,865 → 68,499 | 9,697 → 11,722 | 5 → 4 |

## Replay or run locally

[Either] From a checkout with Python 3.11 or newer, replay the [current capture](LEVEL-PROFILES-V2.jsonl) and the original separately.

    python -IBS modules/benchmarks/level_profiles.py
    python -IBS modules/benchmarks/level_profiles.py --verify docs/LEVEL-PROFILES.jsonl

The replay checks the published digest, rebuilds prompts and limits, checks the trial order, rescores answers and sums reported token counts. It cannot independently verify the model calls.

[Either] For a new run use an already installed local Ollama tag and a fresh path outside the checkout. Add `--reverse` to swap pair order. Review generated text before sharing it.

    python -IBS modules/benchmarks/level_profiles.py --model qwen3:1.7b --record ../trial.jsonl
    python -IBS modules/benchmarks/level_profiles.py --verify ../trial.jsonl
