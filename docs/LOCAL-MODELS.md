<a name="choose-layers-for-a-local-model"></a>

# Local LLM task levels

[Essentials](LOCAL-INTEGRATIONS.md) and [Advanced](UNIVERSAL-INSTALL.md#advanced) support the same five optional levels. **Choose by task.** A level selects one instruction. It cannot install a pack, start a worker, run a test or grant permission. Keep your usual tool and host controls.

<a name="pick-a-starting-point"></a>

## Compare the five levels

| Level | Example task | Minimum remaining tokens |
|---|---|---:|
| [1 · Focus](#level-1) | Describe one function | 96 |
| [2 · Validation](#level-2) | Fix a boundary check | 256 |
| [3 · Retrieval](#level-3) | Find callers of a symbol | 512 |
| [4 · Review](#level-4) | Investigate a regression | 1,024 |
| [5 · Coordination](#level-5) | Plan a migration across modules | 2,048 |

These are conservative heuristics. Each threshold reserves working room after the current input and reply allowance. No model size has a validated level. The [four-run pilot](ADAPTIVE-RESULTS.md) found no consistent improvement over search alone.

[Either] Read the task on standard input. These previews never contact a model.

    echo find callers of calculate | python -B installer/lib/assistance.py
    echo coordinate across files | python -B installer/lib/assistance.py --window 4096 --used 2600 --reply 512
    echo check input | python -B installer/lib/assistance.py --level 2

Auto scans English task cues from the most complex to the simplest and falls back to Focus. The second example requests Coordination and returns Retrieval because 984 tokens remain. Supply the actual context size, tokens already used (including the task) and desired reply reserve. Defaults are 4,096, 0 and 512. The selector does not inspect your host's live token use or free RAM. It refuses a task when even Focus will not fit.

## Optional local assessment

[Either] Use an exact installed Ollama tag. Choose a new private file outside the project. No model downloads or paid endpoints are required.

    python -B installer/lib/assistance.py --probe --model qwen3:1.7b --save ../assessment.json
    echo review a failure | python -B installer/lib/assistance.py --model qwen3:1.7b --assessment ../assessment.json

The probe sends five fixed JSON exercises to the local Ollama service. They check following a brief, inclusive bounds, choosing a cited ID, recognizing a broken boundary and ordering dependencies. The report contains pass flags, latency, truncation and model identity. It does not test real tool calls, repository edits or sustained reliability. If you share results, review the model tag first.

The first failed or truncated check limits Auto to the preceding level, with a minimum of 1. Supplying an assessment checks the live local tag and digest. Reassess after changing weights or runtime. A manual level overrides the model recommendation. The context limit always applies. Without an assessment there is no model ceiling.

<a name="use-one-recipe"></a>
<a name="download-once-and-preview-your-level"></a>
<a name="preview-a-recommended-build"></a>

## Use guidance in a project

[Either] From the full checkout, preview a project default. [Apply and verify](UNIVERSAL-INSTALL.md#apply-and-verify) before requesting a task card.

    python -B installer/integrate.py --project "../my-project" --setup essentials --level auto
    echo find callers | python -B installer/integrate.py --project "../my-project" --assist

A fixed level adds its default instruction to managed guidance. Auto needs a per-task request or an optional hook. Pass the returned `guidance` to your client. Use `--assist --level 4` for a single override. The same context and assessment flags work with `--assist`. To remove a saved level, preview your setup with `--no-level` and review changes before applying. Existing clients and selected packs are retained unless explicitly replaced.

For a host supporting UserPromptSubmit, optionally configure the absolute path to `installer/lib/assistance.py` with `--hook-root` set to your absolute project directory. The hook consumes the event on stdin and emits only the selected instruction for that directory or its descendants. Prefix a prompt with `[no-context]` to skip it. No host settings are modified by this tool. Remove that hook to disconnect it.

<a name="size-3b"></a>
<a name="level-1"></a>

## Level 1 · Focus

Keep a single question or brief in scope. Use a direct answer for simple work.

<a name="size-8b"></a>
<a name="level-2"></a>

## Level 2 · Validation

Ask for a check of the intended result and one edge case. Identify unavailable tests.

<a name="size-14b"></a>
<a name="level-3"></a>

## Level 3 · Retrieval

Look for a relevant definition, caller or project decision. Verify the citation before editing.

<a name="size-32b"></a>
<a name="level-4"></a>

## Level 4 · Review

Check affected callers, the observed failure and a previously working control.

<a name="size-large"></a>
<a name="level-5"></a>

## Level 5 · Coordination

Identify dependencies, compare options and verify related changes together. Any external review still needs separate authorization.

<a name="apply-and-test"></a>
<a name="apply-attach-and-test"></a>

## Moving from an experimental preset

The old Reasoning level bundled two reasoning packs with nine others. Level 5 now guides coordination across related changes. If you only need to reason about a failure, try Review first. Model size alone cannot select the best level. A larger model still has a finite context window.

### Preview an experimental preset

Use the commands below only to inspect an earlier pack combination. For a new project, preview Essentials or Advanced and select one task level independently.

## Historical recipes

Existing project receipts and explicit pack commands remain supported. The [old prompt trial](LEVEL-TRIALS.md) reconstructs these five cumulative recipes from the text below. New levels leave pack selection alone.

<details>
<summary>Legacy previews for reproducing the earlier study</summary>

[Either]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm --part change-preview --part project-review

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm --part change-preview --part project-review --part reasoning-effort --part reasoning-shapes

</details>
