<a name="choose-layers-for-a-local-model"></a>

# Local LLM task levels

[Essentials](LOCAL-INTEGRATIONS.md) and [Advanced](UNIVERSAL-INSTALL.md#advanced) use the same five levels. **Auto is the default for task requests.** It chooses guidance, a reply budget and a writing style from the task and available space. A level cannot install packs, start services or grant permissions.

[Either] Try Auto or select one level. These previews use no model.

    echo find callers of calculate | python -B installer/lib/assistance.py
    echo check input | python -B installer/lib/assistance.py --level 2

<a name="pick-a-starting-point"></a>
<a name="optional-level-profiles"></a>

## Compare the five levels

| Level | Minimum working room | Reply reserve | Maximum added guidance | Ordinary Auto reply |
| --- | ---: | ---: | ---: | --- |
| [1 · Focus](#level-1) | 96 | 96 | 512 | Direct answer |
| [2 · Validation](#level-2) | 256 | 160 | 768 | Result and known test status |
| [3 · Retrieval](#level-3) | 512 | 224 | 1,280 | Source and evidence gaps |
| [4 · Review](#level-4) | 1,024 | 320 | 1,792 | Supported findings in risk order |
| [5 · Coordination](#level-5) | 2,048 | 448 | 2,560 | Dependency order and checks |

Auto uses English task cues and falls back to Focus. The selector needs room for both work and the reply. Coordination needs 2,496 tokens free before the reply reserve. With less space, even a fixed selection can step down. The lower level supplies its own defaults. Draft review refuses a downgrade. If Focus cannot fit, trim the input.

[Either] Override only what you need.

    echo coordinate a migration | python -IBS installer/lib/assistance.py --reply 1024
    echo find a definition | python -IBS installer/lib/assistance.py --reply-style off
    echo review a regression | python -IBS installer/lib/assistance.py --client codex --window 4096 --used 512

`--reply` sets the reserve at every level. The default window is 4,096. Supply `--used` for occupied tokens, including the task and host framing. The planner counts at least the task itself. It estimates new text at one unit per UTF-8 byte unless the host supplies a token counter. It drops duplicate notes and can defer a style hint or whole citation to fit. Check `selected`, `omitted`, `register` and `remaining_tokens` in the result.

Pass `guidance` and `reply_tokens` to your client and check the final prompt size. Hooks provide guidance only. The host controls generation limits and must apply the reply allowance itself.

## Communication

Auto respects saved register settings, explicit styles and disabled controls. For short English requests to report supplied facts, `compact_report` can replace coding procedures with a brief reporting instruction. Try “Summarize the checks in one line. Smoke passed. Integration pending.” If Auto misreads a request, use `--reply-style tight` to keep the ordinary procedure or `--reply-style off` to suppress style hints. Source lookup and host checks are independent.

The [profile comparison](LEVEL-PROFILES.md) measured fewer tokens on repeated examples. Validation lost two coding cases and Coordination gained four. Choose by task and verify results on your own workload.

<a name="opt-in-skills"></a>

## Optional integrations

Task guidance works without extra flags. Keep `--skills` for pack guides, scoped source access or per-skill assessment. Run `python -IBS installer/lib/assistance.py --inventory` to inspect the available controls. Existing hook commands remain compatible.

### Existing pack guidance

Add `--skills --guides` to select relevant short instructions from the [existing pack registry](../modules/adapter-sdk/starlotus_adapter/packs.py). The first eligible level depends on the guide.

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

Use the same flags with `installer/integrate.py --project "/absolute/project" --assist` after installation, or with a scoped `--hook-root` on the standalone tool. Keep normal host permissions, command checks and opt-out settings. Omit the index flags to stop source lookup.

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

By default the first failed or truncated check limits Auto to the preceding level, with a minimum of 1. Supplying an assessment checks the live local tag and digest. Reassess after changing weights or runtime. A manual level overrides the model recommendation. The context limit always applies. Without an assessment there is no model ceiling.

With `--skills`, these same five checks apply independently to output format, boundaries, lookup, regression detection and ordering. The selector skips an optional procedure when its probe failed or was truncated. Other skills remain eligible. This cannot disable a host check. Look at `capabilities` and `omitted` to see the result. A single exercise per capability provides a weak signal.

[Either] Use an existing assessment with the same installed model.

    echo review a failure | python -B installer/lib/assistance.py --skills --model qwen3:1.7b --assessment ../assessment.json

<a name="use-one-recipe"></a>
<a name="download-once-and-preview-your-level"></a>
<a name="preview-a-recommended-build"></a>

## Use guidance in a project

[Either] From the full checkout, preview a project default. [Apply and verify](UNIVERSAL-INSTALL.md#apply-and-verify) before requesting a task card.

    python -B installer/integrate.py --project "../my-project" --setup essentials --level auto
    echo find callers | python -B installer/integrate.py --project "../my-project" --assist

A fixed level saves a fallback task instruction and reply allowance. It includes the writing hint when automatic style is enabled. Omit the level to keep your current setting. For live task selection and communication settings, use `--assist` or a scoped hook. With no saved level, `--assist` uses Auto. Use `--assist --level 4` for a single override. The same context and assessment flags work with `--assist`. To remove a saved level, preview your setup with `--no-level` and review changes before applying. Existing clients and selected packs are retained unless explicitly replaced.

For a host supporting UserPromptSubmit, optionally configure the absolute path to `installer/lib/assistance.py` with `--hook-root` set to your absolute project directory. The hook consumes the event on stdin and emits the selected guidance for that directory or its descendants. Prefix a prompt with `[no-context]` to skip it. No host settings are modified by this tool. Remove that hook to disconnect it.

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
