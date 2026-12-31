# Do level-specific profiles help?

**Keep the shared policy as the starting point.** Both policies passed 67 of 200 coding attempts. The profiles met fewer formatting checks and generated 2,025 more tokens. Focus cut output use on these tasks. Review and Coordination generated longer replies. [Preview either policy](LOCAL-MODELS.md#optional-level-profiles).

## Paired results

Each row compares the same tasks with the shared policy first and the level profile second. Code scores are out of 40 per level and format scores are out of eight. Token counts include both kinds of task.

| Level | Code | Format | Input tokens | Output tokens | Capped |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 Focus | 15 → 15 | 1 → 1 | 9,461 → 9,211 | 1,490 → 774 | 1 → 1 |
| 2 Validation | 18 → 17 | 5 → 2 | 9,679 → 9,607 | 850 → 1,228 | 0 → 0 |
| 3 Retrieval | 11 → 12 | 8 → 7 | 16,011 → 16,023 | 1,778 → 1,865 | 0 → 1 |
| 4 Review | 10 → 11 | 7 → 6 | 16,424 → 16,412 | 2,408 → 4,167 | 1 → 2 |
| 5 Coordination | 13 → 12 | 5 → 7 | 17,290 → 17,246 | 3,171 → 3,688 | 3 → 0 |
| Total | 67 → 67 | 26 → 23 | 68,865 → 68,499 | 9,697 → 11,722 | 5 → 4 |

Across the five levels, Qwen3 1.7B scored 14 → 16 and 0 → 1 on the two systems. Gemma 3 4B scored 18 → 15 and Mistral 7B Instruct scored 35 → 35 on the second system. Each pair is out of 50 coding attempts. The Qwen runs used the same weight digest but different Ollama versions (0.40.22 and 0.40.26). The second system often repeated the supplied bug. These runs cannot identify the cause of that difference.

## What changed

The [runner](../modules/benchmarks/level_profiles.py) crosses ten [Python expression exercises](../modules/benchmarks/level_cases.json) with all five fixed levels. Each level adds two open-text tasks specific to its purpose. Four runs each make 120 local requests. Within a pair both sides use the same task, instruction card, skills, evidence sources and model. Policy order alternates within levels and reverses for the second and fourth runs. No calibration or retry is used.

The shared policy reserves 512 tokens and uses the ordinary communication router. The profile changes the reserve, guidance limit and default Auto wording together. We pass the reserve to the generator as its output ceiling. The synthetic host budgets 768 occupied tokens in a 4,096-token window. Added text uses the byte estimate. Actual usage comes from the local runtime. The planner deferred the style hint on one Focus coding case per run to fit evidence. All runs used temperature zero and seed 317.

The evaluator checks exact types and values across each input grid using a restricted expression reader. It never executes model code. Format checks look for exact text, a single line or ordered identifiers. An answer can repeat a prompt or invent details and still pass an identifier check. Incomplete generations fail both scoring rules. The recorded text is untrusted model output.

These are repeated development examples from one operator. A one-case change cannot establish superiority. This comparison measures the whole profile and cannot attribute an effect to a single setting. It does not measure ordinary repository repairs or the quality of a human explanation.

## Replay or run locally

[Either] From a checkout with Python 3.11 or newer, replay the [capture](LEVEL-PROFILES.jsonl) offline.

    python -IBS modules/benchmarks/level_profiles.py

The replay checks the published digest, rebuilds prompts and limits, checks the trial order, rescores answers and sums reported token counts. It cannot independently verify the model calls.

[Either] For a new run use an already installed local Ollama tag and a fresh path outside the checkout. Add `--reverse` to swap pair order. Review generated text before sharing it.

    python -IBS modules/benchmarks/level_profiles.py --model qwen3:1.7b --record ../trial.jsonl
    python -IBS modules/benchmarks/level_profiles.py --verify ../trial.jsonl
