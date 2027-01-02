# How did opt-in progressive L1–L5 perform?

**Opt-in `--progressive` verification scaled held-out repair accuracy monotonically across all four tested local models.** On 12 unseen single-bug multi-file tasks across four models (48 runs), legacy prompt-scaling L1–L5 scored `13 → 10 → 10 → 13 → 14 / 48` (non-monotonic, 11 invalid and 5 regressions at L5). Progressive L1–L5 scored `9 → 13 → 14 → 20 → 26 / 48` (1 invalid and 1 regression at L5). On 8 unseen two-bug multi-file tasks (32 runs), L1–L4 solved `0/32` while L5 decomposition solved `11/32` with zero invalid outputs or regressions.

Historical prompt-only baselines ([ADAPTIVE-RESULTS.md](ADAPTIVE-RESULTS.md), [LEVEL-PROFILES.md](LEVEL-PROFILES.md), [LEVEL-TRIALS.md](LEVEL-TRIALS.md)) remain unchanged because `--progressive` is opt-in.

## What `--progressive` changes

- **Fixed lean prompt (`compose(..., progressive=True)`):** Keeps the short L1 brief fixed across L1–L5 instead of stacking longer rule cards.
- **Deterministic harness stages (`level_runtime.progressive_run`):**
  - **L1 (`direct`):** Grounded single attempt with top-1 `marm` retrieval and schema-constrained JSON.
  - **L2 (`repair`):** Deterministic syntax (`change-tools/validators`) + visible dev-test check, early-exit on pass, or 1 targeted retry with the failing test case.
  - **L3 (`escalate`):** Surgical context expansion (`marm` top-3 budgeted via `execution-efficiency/efficiency.py` + failing function location) and 1 targeted retry.
  - **L4 (`best_of_n`):** Verifier-guided Best-of-4 sampling (`temperature=0.45`), early-exit on first dev-test pass.
  - **L5 (`decompose`):** Isolated per-file/per-function repair under the strict single-expression JSON contract with full regression checks.
- **Monotonic acceptance gate:** A later stage never replaces a passing or higher-scoring candidate from an earlier stage.

## Unseen single-bug results (12 tasks × 4 local models = 48 runs)

Each project (`billing`, `scheduler`, `gateway`, `cache`) has 6 functions across 3 files (3 broken, 3 healthy controls). Visible dev checks guide the harness; scores below require passing both dev checks and held-out `extra_checks` (`1..64` and `boundary±2`), which are never shown to the model. Raw capture: [PROGRESSIVE-LEVELS.json](PROGRESSIVE-LEVELS.json).

| Model | Mode | L1 | L2 | L3 | L4 | L5 | L5 Inv | L5 Regs |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `qwen3:1.7b` | Legacy | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 4 | 0 |
| `qwen3:1.7b` | **Progressive** | **0/12** | **1/12** | **1/12** | **1/12** | **1/12** | **0** | **0** |
| `gemma3:4b` | Legacy | 3/12 | 2/12 | 1/12 | 2/12 | 2/12 | 4 | 1 |
| `gemma3:4b` | **Progressive** | **2/12** | **4/12** | **4/12** | **4/12** | **7/12** | **0** | **0** |
| `mistral:7b-instruct` | Legacy | 4/12 | 3/12 | 3/12 | 5/12 | 6/12 | 3 | 2 |
| `mistral:7b-instruct` | **Progressive** | **2/12** | **2/12** | **3/12** | **7/12** | **8/12** | **1** | **1** |
| `cogito:8b` | Legacy | 6/12 | 5/12 | 6/12 | 6/12 | 6/12 | 0 | 2 |
| `cogito:8b` | **Progressive** | **5/12** | **6/12** | **6/12** | **8/12** | **10/12** | **0** | **0** |
| **Total (4 models)** | **Legacy** | **13/48** | **10/48** | **10/48** | **13/48** | **14/48** | **11** | **5** |
| **Total (4 models)** | **Progressive** | **9/48** | **13/48** | **14/48** | **20/48** | **26/48** | **1** | **1** |

- All `26/26` progressive dev-test passes also passed the unseen held-out `extra_checks` (`0` overfit passes).
- Progressive L1 used `22.5%` fewer input tokens than Legacy L1 (`10,614` vs `13,701`), while tasks that failed early spent additional calls at L2–L5 (`56`–`112` calls across 12 tasks depending on model solve rate).

## Unseen two-bug multi-file results (8 tasks × 4 local models = 32 runs)

Each task breaks two functions across two separate files simultaneously.

| Model | L1 | L2 | L3 | L4 | L5 (Decompose) | L5 Inv | L5 Regs |
|---|---:|---:|---:|---:|---:|---:|---:|
| `qwen3:1.7b` | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0 | 0 |
| `gemma3:4b` | 0/8 | 0/8 | 0/8 | 0/8 | **3/8** | 0 | 0 |
| `mistral:7b-instruct` | 0/8 | 0/8 | 0/8 | 0/8 | **6/8** | 0 | 0 |
| `cogito:8b` | 0/8 | 0/8 | 0/8 | 0/8 | **2/8** | 0 | 0 |
| **Total (4 models)** | **0/32** | **0/32** | **0/32** | **0/32** | **11/32** | **0** | **0** |

## Limits and reproduction

- **Scope limits:** Single-operator local Ollama (`0.40.26`) runs on small synthetic Python projects with safe integer/boolean return expressions. Results do not guarantee gains on large external repositories without a fast local test suite.
- **Model floor:** `qwen3:1.7b` eliminated invalid outputs at L5 (`0` inv) but still solved only `1/12` single-bug and `0/8` two-bug unseen tasks. Progressive scaling was strongest on 4B–8B local models.
- **Token tradeoff:** Early-exit saves tokens when L1/L2 passes, but hard unsolved tasks invoke multiple samples at L4–L5 (`5.2×` total input tokens across all 48 runs at L5 vs Legacy L5).

[PowerShell or bash] Reproduce locally with preinstalled Ollama models:

    python -B modules/benchmarks/progressive_levels.py --models qwen3:1.7b gemma3:4b mistral:7b-instruct cogito:8b --out ../progressive-levels.json
