# Do short task instructions help local models?

In four local runs, indexed search alone passed **10 of 32** cases. Automatic selection passed **9 of 32** with 12.3% more input tokens. No fixed level beat search on the total. Keep [task guidance](LOCAL-MODELS.md) optional. This pilot gives no reason to choose a level by parameter count.

## Results

Each cell below counts correct answers on the same eight short Python expression tasks. A and B identify separate runs of the same Qwen weights on different systems. These are eight distinct tasks, repeated across four runs.

| Model | Probe ceiling | Search | L1 | L2 | L3 | L4 | L5 | Auto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 1.7B A | 3 | 3 | 2 | 2 | 1 | 2 | 2 | 3 |
| Qwen3 1.7B B | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| Gemma 3 4B | 3 | 4 | 3 | 4 | 4 | 3 | 4 | 3 |
| Mistral 7B Instruct | 3 | 2 | 2 | 3 | 5 | 2 | 2 | 3 |
| **Total correct** | | **10** | **7** | **9** | **10** | **7** | **9** | **9** |
| Invalid answers | | 8 | 4 | 7 | 10 | 11 | 10 | 9 |
| Input tokens | | 5,729 | 6,241 | 6,353 | 6,745 | 6,609 | 6,673 | 6,432 |
| Output tokens | | 851 | 771 | 819 | 867 | 918 | 980 | 744 |
| Summed request seconds | | 39.42 | 17.05 | 16.03 | 16.17 | 18.47 | 18.14 | 14.22 |

Mistral improved from two correct answers to five with Level 3. Qwen A fell from three to one. Qwen B failed an earlier calibration check than A. Runtime versions and hardware differed, and the cause is unknown. All four runs missed the fourth probe. Auto selected only levels 1–3. Levels 4 and 5 were tested explicitly. This does not validate the heuristic thresholds or establish which setting to use for a particular model.

## Method

The [runner](../modules/benchmarks/adaptive_levels.py) used three model families already available on local Ollama. Run A used 0.40.22 and the other three used 0.40.26. Five fixed, structured exercises per run preceded 56 task requests. Every task used the same indexed notes for all seven conditions. The baseline received no task card. We rotated the order by task, with search first on the first task. Timing includes model loading and cache effects. The request totals omit calibration and index construction. Do not infer a speed advantage.

Each condition used one seed (211), temperature zero, 4,096 context tokens and a 96-token output limit. The selector reserved 512 tokens for the existing prompt. The [restricted scorer](../modules/benchmarks/tasks.py) checks syntax and behavior over fixed examples without executing generated Python. Familiar tasks, repeated questions, small samples and one operator limit the result. The [historical pack trial](LEVEL-TRIALS.md) used different prompts and settings. These runs cannot measure human review, tool dispatch or repository repair.

## Reproduce

[Either] In a trusted full checkout, rebuild the indexed prompts and rescore the [four recorded runs](ADAPTIVE-TRIAL.jsonl) offline.

    python -I -S -B modules/benchmarks/adaptive_levels.py

[Either] For a fresh comparison, use an already installed local model and a new private output file. Recording will make 61 loopback requests for generation, plus local metadata checks. Inspect the output before sharing it.

    python -I -S -B modules/benchmarks/adaptive_levels.py --record ../run.jsonl --model qwen3:1.7b
    python -I -S -B modules/benchmarks/adaptive_levels.py --verify ../run.jsonl

The verifier checks task order, guidance choice, prompt digests, scores and the published file digest. Calibration outcomes, token counts and timings are reported observations. Replay cannot authenticate model execution. Benchmark runs never count toward the [ordinary session target](REPOSITORY-STUDY.md#ordinary-sessions).

## Measure a real session

Follow the [private diary setup](REPOSITORY-STUDY.md#ordinary-sessions) with normal search available. On the start command add `--setup essentials` or `--setup advanced`. Add `--level auto` or a number only if guidance is actually in use. The existing comparison arm (stock, keyword or essentials) describes the search condition separately. For example, a session using Advanced tools can still have keyword as its search condition.

Record [decision impact and correction time](REPAIR-WORKFLOW.md#measure-ordinary-work) at finish. The local report groups outcomes under each host, arm and `by_setup` entry. The level records the chosen mode for the whole session. Omit setup and level if unknown. Earlier sessions without these fields stay in the overall totals. No collection starts when you select a setup.
