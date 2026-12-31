<a name="choose-layers-for-a-local-model"></a>

# Local LLM task levels

[Essentials](LOCAL-INTEGRATIONS.md) and [Advanced](UNIVERSAL-INSTALL.md#advanced) support the same five optional levels. **Choose by task.** By default a level selects one instruction. [Opt-in skills](#opt-in-skills) add task-specific help. Selecting a level cannot install a pack, start a worker or grant permission. Keep your usual tool and host controls.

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

## Opt-in skills

Start with ordinary search. The [component pilot](LEVEL-COMPONENTS.md) found 19 correct answers with indexed notes and 17 with the combination across 40 repeated exercises. Try one policy at a time. Neither installation mode turns this on automatically.

[Either] From the checkout or the extracted Essentials tools, inspect the registry and preview the exact context.

    python -IBS installer/lib/assistance.py --inventory
    echo review a regression | python -IBS installer/lib/assistance.py --skills
    echo find price | python -IBS installer/lib/assistance.py --skills --guides --client codex
    echo describe this | python -IBS installer/lib/assistance.py --skills --reply-style off
    echo check a limit | python -IBS installer/lib/assistance.py --skills --level 2 --window 4096 --used 512 --reply 256

The result includes selected and omitted items, individual costs, the final supplement and the remaining allowance. A host should supply measured occupied tokens including the task, system prompts and message framing. By default the tool estimates new text conservatively using one unit per UTF-8 byte. Verify the final prompt against the actual provider limit. The Python interface accepts a trusted token counter. The existing context planner reserves the reply, keeps the task card, drops exact duplicate notes and fits optional items by priority. A whole citation can be deferred. The reader will not supply a caller by itself if its matching definition is too large.

The communication router selects a reply style for this turn. Use `--reply-style off` for machine-only replies or choose a style such as `procedure` or `explain`. The style never rewrites retrieved text, patches, checks or warnings.

### Optional level profiles

Add `--level-profile` to `--skills` to try different budgets and writing guidance for this turn. Both setups keep the shared policy by default. [See the paired comparison](LEVEL-PROFILES.md) before choosing.

[Either] Compare the same request with and without the profile.

    echo review a regression | python -IBS installer/lib/assistance.py --skills
    echo review a regression | python -IBS installer/lib/assistance.py --skills --level-profile

| Level | Reply reserve | Maximum added guidance | Ordinary Auto reply |
| --- | ---: | ---: | --- |
| 1 Focus | 96 | 512 | Direct answer |
| 2 Validation | 160 | 768 | Requested result and known test status |
| 3 Retrieval | 224 | 1,280 | Brief source citation and evidence gaps |
| 4 Review | 320 | 1,792 | Supported findings in risk order |
| 5 Coordination | 448 | 2,560 | Requested sequence once |

These are starting values. With the shared policy the reply reserve is 512 and guidance can use all available space. With profiles, the selector checks each level's minimum working room plus its reply reserve. For example, Coordination needs at least 2,496 free tokens before reserving a reply. If space is tight, the preview can step down and use the lower level's settings. Draft review refuses a downgrade. A positive `--reply` overrides the reserve at every level.

Profiles shorten the task card and ordinary Auto reply. For coding requests, Validation still asks for boundary checks and Coordination asks for dependency order, integration and rollback. Supply extra output room for a long patch or a detailed plan.

For a short English request to report supplied facts, Auto can replace optional coding instructions with a brief reporting prompt. For example, try "Summarize the test results in one line. Unit passed. Integration pending." Check `compact_report` in the preview. This wording rule looks for a reporting verb and a constraint such as brevity, identifiers or order. It can misclassify a mixed request. An explicit `--reply-style` such as `tight` keeps the ordinary procedure. Source lookup, explicit guides and host verification controls remain independent.

[Either] Reserve a longer reply while retaining Coordination guidance.

    echo coordinate a migration | python -IBS installer/lib/assistance.py --skills --level-profile --reply 1024

The guidance limit counts host tokens when a counter is supplied and otherwise uses the conservative byte estimate. The planner can omit the style hint to keep evidence. Check `selected`, `omitted` and `register` for what actually fit. The profile customizes the ordinary `tight` Auto hint. Explicit styles, saved registers, requests for procedures or explanations and disabled controls still apply. Use `--inventory` to see the five profiles.

Hosts should pass `reply_tokens` to their generation limit and check the final prompt size. A preview reserves room only. A prompt hook supplies guidance and cannot set a provider's output limit. Installed clients can use the same flags with `--assist`.

### Existing pack guidance

Add `--guides` to select relevant short instructions from the [existing pack registry](../modules/adapter-sdk/starlotus_adapter/packs.py). The first eligible level depends on the guide.

| Level | Additional guides available on matching tasks |
|---|---|
| Focus | Constitution and command review |
| Validation | Methodology |
| Retrieval | Master index, MARM and retrieval playbook |
| Review | Reasoning effort and reasoning shapes |
| Coordination | Staged context (ICM) |

The standalone tool defaults to the generic client. Set `--client` to the actual harness for client-specific preferences. Installed assistance consults the active clients and managed project settings. An off or watch pack cannot inject a guide, and a disabled MARM pack prevents a code lookup. The communication policy also respects saved reply and style switches. A guide never enables the service it describes.

The model pilot evaluates the five core task skills. The extra pack guidance has separate routing checks for each of nine triggers, irrelevant prompts, disabled modes and level limits. Its effect on coding accuracy remains unmeasured.

### Source context

[Either] First [index selected Python files](REPAIR-WORKFLOW.md#find-code-before-an-edit). Replace both absolute paths and the project ID with your own. Keep the index outside the source tree. Quote paths containing spaces.

    echo find price | python -IBS installer/lib/assistance.py --skills --code-index "/absolute/private/source.db" --source-root "/absolute/project" --index-project Shop

Levels 3?5 can attach untrusted source excerpts with line numbers and hashes. The reader checks selected files against their current contents. If `lookup` is `stale`, refresh the changed files before continuing. Include newly added files explicitly. Access to a source index can expose project code to the receiving client. Enable it only in a trusted client with an approved project. A matching hook or installed project must have the same root. A prompt starting with `[no-context]` suppresses the supplement.

Use the same flags with `installer/integrate.py --project "/absolute/project" --assist` after installation, or with a scoped `--hook-root` on the standalone tool. Keep normal host permissions, command checks and opt-out settings. Remove `--skills` and its extra flags to return to the original card.

### Validation and correction in a host

The CLI and prompt hook prepare context only. For draft review, the trusted host calls [assist_and_review](../installer/lib/assistance.py) with the same parsed options and a project-bound source index. The host chooses the policy and callbacks independently of the model. Explicitly disabled verification or preview prevents the request. It supplies one policy per file and returns one [change proposal](../modules/change-tools/contract.py) per policy. Each proposal needs the current SHA-256. The host must independently decide whether to apply any change.

```python
from installer.lib import assistance

# args contains the selected level, skills and scoped source settings.
policies = [{"file": "price.py", "validators": {"functions": {"price": ["cost"]}}}]
report = assistance.assist_and_review(
    task, args, policies, propose, controls, count=token_count, passages=notes
)
```

- `propose(plan, reason)` returns a list of draft dictionaries. Its first reason is `None`. Only the host can call a model. Keep each request within its own budget.
- `controls(drafts)` checks a mapping of filenames to proposed bytes. Return exactly `True` or a short, non-sensitive failure description. The host owns isolation and test execution. Never execute model output in a trusted environment.
- Levels 2?3 check one proposal against structured validators. Review requires host controls, and Coordination can check up to eight files together in one directory. Levels 4?5 allow at most one correction. A missing control or reduced review level stops the operation. A failed group yields no proposal.
- `checked` means the stated checks passed. Inspect `scope`, the source hashes and any failures. A structural check cannot establish behavior. The runtime never writes a patch, grants permissions or launches a worker.

See [the executable examples](../installer/tests/test_level_runtime.py) for both setups, failed controls, source drift and coordinated checks.

## Optional local assessment

[Either] Use an exact installed Ollama tag. Choose a new private file outside the project. No model downloads or paid endpoints are required.

    python -B installer/lib/assistance.py --probe --model qwen3:1.7b --save ../assessment.json
    echo review a failure | python -B installer/lib/assistance.py --model qwen3:1.7b --assessment ../assessment.json

The probe sends five fixed JSON exercises to the local Ollama service. They check following a brief, inclusive bounds, choosing a cited ID, recognizing a broken boundary and ordering dependencies. The report contains pass flags, latency, truncation and model identity. It does not test real tool calls, repository edits or sustained reliability. If you share results, review the model tag first.

In card mode the first failed or truncated check limits Auto to the preceding level, with a minimum of 1. Supplying an assessment checks the live local tag and digest. Reassess after changing weights or runtime. A manual level overrides the model recommendation. The context limit always applies. Without an assessment there is no model ceiling.

In skills mode these same five checks apply independently to output format, boundaries, lookup, regression detection and ordering. The selector skips an optional procedure when its probe failed or was truncated. Other skills remain eligible. This cannot disable a host check. Look at `capabilities` and `omitted` to see the result. A single exercise per capability provides a weak signal.

[Either] Use an existing assessment with the same installed model.

    echo review a failure | python -B installer/lib/assistance.py --skills --model qwen3:1.7b --assessment ../assessment.json

<a name="use-one-recipe"></a>
<a name="download-once-and-preview-your-level"></a>
<a name="preview-a-recommended-build"></a>

## Use guidance in a project

[Either] From the full checkout, preview a project default. [Apply and verify](UNIVERSAL-INSTALL.md#apply-and-verify) before requesting a task card.

    python -B installer/integrate.py --project "../my-project" --setup essentials --level auto
    echo find callers | python -B installer/integrate.py --project "../my-project" --assist

A fixed level adds its default instruction to managed guidance. Auto needs a per-task request or an optional hook. Pass the returned `guidance` to your client. Use `--assist --level 4` for a single override. The same context and assessment flags work with `--assist`. To remove a saved level, preview your setup with `--no-level` and review changes before applying. Existing clients and selected packs are retained unless explicitly replaced.

For a host supporting UserPromptSubmit, optionally configure the absolute path to `installer/lib/assistance.py` with `--hook-root` set to your absolute project directory. The hook consumes the event on stdin and emits the selected card or skill supplement for that directory or its descendants. Prefix a prompt with `[no-context]` to skip it. No host settings are modified by this tool. Remove that hook to disconnect it.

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
