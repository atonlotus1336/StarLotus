<a name="choose-layers-for-a-local-model"></a>

# Local LLM setup levels

[Front page](../README.md) · [All parts](parts/README.md) · [Installer](UNIVERSAL-INSTALL.md) · [Pack controls](PACK-CONTROLS.md)

**Start with [Essentials](LOCAL-INTEGRATIONS.md).** Try cited search and test the command guard before adding instructions. Hook registration is optional.

Levels 1–5 are experimental guidance and token-budget presets. Choose by task. Model size has no validated mapping to a level. Higher levels carry no accuracy guarantee. In one eight-task Qwen3 1.7B trial, indexed search used 1,429 input tokens and solved 2 tasks. Levels 1 and 3 solved 1 each. Full used 10,621 input tokens (7.4× search) and solved 3.

| Preset | Search | L1 | L2 | L3 | L4 | L5 | Full |
|---|---:|---:|---:|---:|---:|---:|---:|
| Total input tokens | 1,429 | 2,749 | 3,509 | 4,181 | 4,925 | 5,205 | 10,621 |
| Solved out of 8 | 2 | 1 | 2 | 1 | 2 | 3 | 3 |

**Choose by task.** Begin with the smallest level that covers your next action. Parameter count alone cannot predict tool use or available context. Compare the same task with and without guidance. [Review the local pilot](LEVEL-TRIALS.md) for the measured scope.

<a name="pick-a-starting-point"></a>

## Compare the five levels

| Task | Level | Total packs | Guidance included | Guidance words |
|---|---|---:|---|---:|
| Follow a brief | [Level 1 · Focus](#level-1) | 3 | Keep one task in focus | 123 |
| Validate a draft | [Level 2 · Checks](#level-2) | 5 | Check a small edit | 186 |
| Find evidence | [Level 3 · Retrieval](#level-3) | 7 | Find the right source | 242 |
| Review a change | [Level 4 · Review](#level-4) | 9 | Review edits before writing | 309 |
| Compare approaches | [Level 5 · Reasoning](#level-5) | 11 | Compare competing options | 333 |

**How to read the numbers.** Word counts measure the complete generated `STARLOTUS.md` for a clean generic install with default settings, split on whitespace including markup. Your tokenizer, conversation, files and tool output determine how much context you actually use.

- **Small context window or limited memory.** Try a lower level if the answer gets cut off, the machine starts swapping or the model forgets the first instruction. Trim unrelated files and long tool results first.
- **Chat only.** Open [the Constitution example](parts/examples/constitution.md) and paste the guidance into a new chat. Add one instruction at a time. A prompt alone cannot check or write files.

<a name="use-one-recipe"></a>

<a name="download-once-and-preview-your-level"></a>

<a name="preview-a-recommended-build"></a>

## Preview an experimental preset

Use [the project installer](UNIVERSAL-INSTALL.md#run-it-yourself) from the extracted StarLotus folder. Replace `"../my-project"` with the quoted path to your project. If an agent is installing for you, use [the setup request](UNIVERSAL-INSTALL.md#give-this-to-a-coding-agent) with your level.

The examples choose a generic client so you can attach the rules yourself. For a [supported client](UNIVERSAL-INSTALL.md), use its harness ID instead of `generic`. On an existing install, omit `--harness generic` to keep the current clients. Selections add to earlier packs, so check the preview for the actual total. You can omit any unwanted `--part NAME` pair.

<a name="size-3b"></a>
<a name="level-1"></a>

## Level 1 · Focus

**Follow a brief · 3 packs total.** Start with Constitution, ICM Workspace and Caveman.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Use this when the model loses track of the question after reading a long file. [Constitution](parts/constitution/README.md) tells it which instructions take priority. [ICM Workspace](parts/icm/README.md) narrows the work to one stage. [Caveman](parts/caveman/README.md) keeps routine replies short.

**Try it** with two notes labeled “current” and “later.” Ask for one next step from the current note and the line that supports it. If the model mixes the notes, give it only the current note. Drop Caveman first if short answers omit important details.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman

[Apply and test Level 1](#apply-and-test)

<a name="size-8b"></a>
<a name="level-2"></a>

## Level 2 · Checks

**Validate a draft · 5 packs total.** Includes Level 1 and adds Execution Efficiency and Verified Execution.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

A coding assistant may follow a short task well and still run out of room for the answer after reading tool output. [Execution Efficiency](parts/execution-efficiency/README.md) helps decide what to keep. [Verified Execution](parts/verified-execution/README.md) checks a proposed text edit against rules you supply independently.

**Try it** on a disposable file with a line that must stay unchanged. Ask for a draft that would change that line. The check should stop the edit. Set up the trusted policy first. If the checker or policy is unavailable, leave the file untouched. For a chat client without tools, use the Level 1 guidance.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution

[Apply and test Level 2](#apply-and-test)

<a name="size-14b"></a>
<a name="level-3"></a>

## Level 3 · Retrieval

**Find evidence · 7 packs total.** Includes Level 2 and adds Master Index and MARM Retrieval.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Choose this when the model can explain a document but keeps opening the wrong one. [Master Index](parts/master-index/README.md) directs it to the right resource. [MARM Retrieval](parts/marm/README.md) follows links between records so a claim can be traced to its source. Point the index at your project and configure a small set of approved records before relying on retrieval.

**Try it** with a decision that links to a design note. Ask the assistant to name the decision and cite the note. Remove the link in a test copy and repeat. It should flag the missing evidence. Skip these two packs if all your work fits in one file.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm

[Apply and test Level 3](#apply-and-test)

<a name="size-32b"></a>
<a name="level-4"></a>

## Level 4 · Review

**Review a change · 9 packs total.** Includes Level 3 and adds Change Preview and Project Review.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Use this for projects where a plausible revision to the wrong paragraph is costly. [Change Preview](parts/change-preview/README.md) shows the proposed replacement in context. [Project Review](parts/project-review/README.md) gives a person the final decision at the terminal. These checks can also be useful on smaller models whenever edits matter.

**Try it** by requesting a one-line replacement in a scratch file. Reject the proposal and verify the original file is unchanged. If the client cannot pause for a human decision, keep the task read-only and review the draft yourself.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm --part change-preview --part project-review

[Apply and test Level 4](#apply-and-test)

<a name="size-large"></a>
<a name="level-5"></a>

## Level 5 · Reasoning

**Compare approaches · 11 packs total.** Includes Level 4 and adds Reasoning Effort and Reasoning Shapes.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Try this when a decision has real tradeoffs. [Reasoning Effort](parts/reasoning-effort/README.md) scales the checks to the consequences of a mistake. [Reasoning Shapes](parts/reasoning-shapes/README.md) helps the model compare options using the same criteria. A simple lookup still needs only a short answer.

**Try it** by asking the assistant to compare two storage options on cost and recovery time. Ask what evidence would change its recommendation. Then ask for a single filename. If both replies turn into long reports, keep the comparison rules for planning tasks only.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm --part change-preview --part project-review --part reasoning-effort --part reasoning-shapes

[Apply and test Level 5](#apply-and-test)

<a name="apply-and-test"></a>

<a name="apply-attach-and-test"></a>

## Test your selection

Follow [Apply and verify](UNIVERSAL-INSTALL.md#apply-and-verify) with the preview you chose. After attaching the instructions, start a new session and repeat the trial for your level. Check the result, missed instructions and time to finish. Add further packs individually with a [Custom install](UNIVERSAL-INSTALL.md#custom).

## Scale back

To step from Level 2 (five packs) to Level 1 (three packs), preview removal of the two extra packs. To return to the immediately previous selection, preview rollback instead. Choose one command. Review the result before repeating it with `--apply --yes`. Verify again and refresh any instructions you pasted manually.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --remove --part execution-efficiency --part verified-execution
    python -B installer/integrate.py --project "../my-project" --rollback

To keep a pack available but change when it applies, see [the mode controls](PACK-CONTROLS.md). Keep required safety checks in place regardless of model size.
