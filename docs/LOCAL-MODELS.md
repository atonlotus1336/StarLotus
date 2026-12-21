<a name="choose-layers-for-a-local-model"></a>

# Local LLM setup levels

[Front page](../README.md) · [All parts](parts/README.md) · [Installer](UNIVERSAL-INSTALL.md) · [Pack controls](PACK-CONTROLS.md)

**One download, five setups.** Each level is a suggested group of StarLotus packs for a local coding assistant. One pack adds one layer of guidance or tooling. You supply the model and the app that runs it.

1. Find the parameter count in your model name or model card. **7B** means seven billion parameters. Use that number even if the filename also says Q4 or lists a size in GB.
2. Pick the matching level below. For a 7B coding assistant, choose **Level 2**. Its five packs already include all three from Level 1.
3. Use the single preview command under your level. You can skip the earlier commands. Each command lists the pack names explicitly, so you can remove any pair you don't need.

<a name="pick-a-starting-point"></a>

## Compare the five levels

| Model size | Level | Total packs | What you gain | Guidance words |
|---|---|---:|---|---:|
| Up to 3B | [Level 1 · Focus](#size-3b) | 3 | Keep one task in focus | 123 |
| Over 3B to 8B | [Level 2 · Checks](#size-8b) | 5 | Check a small edit | 186 |
| Over 8B to 14B | [Level 3 · Retrieval](#size-14b) | 7 | Find the right source | 242 |
| Over 14B to 32B | [Level 4 · Review](#size-32b) | 9 | Review edits before writing | 309 |
| Over 32B | [Level 5 · Reasoning](#size-large) | 11 | Compare competing options | 333 |

**How to read the numbers.** The size ranges are recommendations for coding tasks. They have not been benchmarked against individual models. Word counts measure the complete generated `STARLOTUS.md` for a clean generic install with default settings, split on whitespace including markup. Your tokenizer, conversation, files and tool output determine how much context you actually use.

- **Small context window or limited memory.** Try a lower level if the answer gets cut off, the machine starts swapping or the model forgets the first instruction. Trim unrelated files and long tool results first.
- **Quantized or mixture-of-experts model.** A label like Q4 describes how weights are stored. For models with different active and total parameter counts, try the smaller selection first. Judge it on the same task you normally run.
- **Chat only.** Open [the Constitution example](parts/examples/constitution.md) and paste the guidance into a new chat. Add one instruction at a time. A prompt alone cannot check or write files.

<a name="use-one-recipe"></a>

## Download once and preview your level

On the StarLotus repository home page on GitHub, select **Code → Download ZIP**. Extract the ZIP outside the project you want to improve. If you already have a trusted checkout, use it directly. The level names are guide labels. The commands use the installer's existing `--part` option.

**With a coding agent**, open the project in your client and start a new chat. Paste the following request with the command for your level. Provide the location of your trusted StarLotus checkout.

> Use the attached command as a preview. Replace the example project path with the absolute path of my open project. Follow docs/UNIVERSAL-INSTALL.md from the separate StarLotus folder. Show the selected packs, destination files and any manual steps. Wait for my approval before applying. Verify afterward and tell me how to attach the guidance. Stop if the preview is blocked or would replace existing client settings.

**By hand**, start at the Windows desktop. Open File Explorer, open the extracted StarLotus folder containing `installer`, type `powershell` in the address bar and press Enter. On Linux or macOS, open a terminal in that folder. Use Python 3.11 or newer and substitute `python3` if needed. Replace `"../my-project"` with the quoted path of an existing project outside the kit.

The examples choose a generic client so you can attach the rules yourself. For a [supported client](UNIVERSAL-INSTALL.md), use its harness ID instead of `generic`. On an existing install, omit `--harness generic` to keep the current clients. Selections add to earlier packs, so check the preview for the actual total. You can omit any unwanted `--part NAME` pair.

<a name="size-3b"></a>

## Level 1 · Focus

**Up to 3B · 3 packs total.** Start with Constitution, ICM Workspace and Caveman.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Use this when the model loses track of the question after reading a long file. [Constitution](parts/constitution/README.md) tells it which instructions take priority. [ICM Workspace](parts/icm/README.md) narrows the work to one stage. [Caveman](parts/caveman/README.md) keeps routine replies short.

**Try it** with two notes labeled “current” and “later.” Ask for one next step from the current note and the line that supports it. If the model mixes the notes, give it only the current note. Drop Caveman first if short answers omit important details.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman

[Apply and test Level 1](#apply-and-test)

<a name="size-8b"></a>

## Level 2 · Checks

**Over 3B to 8B · 5 packs total.** Includes Level 1 and adds Execution Efficiency and Verified Execution.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

A 7B coding assistant may follow a short task well and still run out of room for the answer after reading tool output. [Execution Efficiency](parts/execution-efficiency/README.md) helps decide what to keep. [Verified Execution](parts/verified-execution/README.md) checks a proposed text edit against rules you supply independently.

**Try it** on a disposable file with a line that must stay unchanged. Ask for a draft that would change that line. The check should stop the edit. Set up the trusted policy first. If the checker or policy is unavailable, leave the file untouched. For a chat client without tools, use the Level 1 guidance.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution

[Apply and test Level 2](#apply-and-test)

<a name="size-14b"></a>

## Level 3 · Retrieval

**Over 8B to 14B · 7 packs total.** Includes Level 2 and adds Master Index and MARM Retrieval.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Choose this when the model can explain a document but keeps opening the wrong one. [Master Index](parts/master-index/README.md) directs it to the right resource. [MARM Retrieval](parts/marm/README.md) follows links between records so a claim can be traced to its source. Point the index at your project and configure a small set of approved records before relying on retrieval.

**Try it** with a decision that links to a design note. Ask the assistant to name the decision and cite the note. Remove the link in a test copy and repeat. It should flag the missing evidence. Skip these two packs if all your work fits in one file.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm

[Apply and test Level 3](#apply-and-test)

<a name="size-32b"></a>

## Level 4 · Review

**Over 14B to 32B · 9 packs total.** Includes Level 3 and adds Change Preview and Project Review.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Use this for projects where a plausible revision to the wrong paragraph is costly. [Change Preview](parts/change-preview/README.md) shows the proposed replacement in context. [Project Review](parts/project-review/README.md) gives a person the final decision at the terminal. These checks can also be useful on smaller models whenever edits matter.

**Try it** by requesting a one-line replacement in a scratch file. Reject the proposal and verify the original file is unchanged. If the client cannot pause for a human decision, keep the task read-only and review the draft yourself.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm --part change-preview --part project-review

[Apply and test Level 4](#apply-and-test)

<a name="size-large"></a>

## Level 5 · Reasoning

**Over 32B · 11 packs total.** Includes Level 4 and adds Reasoning Effort and Reasoning Shapes.

[Download and setup instructions](#download-once-and-preview-your-level) · [Compare levels](#compare-the-five-levels)

Try this on a larger model, including a 70B model, when a decision has real tradeoffs. [Reasoning Effort](parts/reasoning-effort/README.md) scales the checks to the consequences of a mistake. [Reasoning Shapes](parts/reasoning-shapes/README.md) helps the model compare options using the same criteria. A simple lookup still needs only a short answer.

**Try it** by asking the assistant to compare two storage options on cost and recovery time. Ask what evidence would change its recommendation. Then ask for a single filename. If both replies turn into long reports, keep the comparison rules for planning tasks only.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness generic --part constitution --part icm --part caveman --part execution-efficiency --part verified-execution --part master-index --part marm --part change-preview --part project-review --part reasoning-effort --part reasoning-shapes

[Apply and test Level 5](#apply-and-test)

<a name="apply-and-test"></a>

## Apply, attach and test

1. Check for `DRY-RUN` and read the selected packs, hosts and file paths. For `BLOCKED`, stop and read `next_step`.
2. If you approve, repeat your exact preview command with ` --apply --yes` at the end. After `PASS`, run the verification command below with the same project path.
3. For a generic client, open the project folder and attach `STARLOTUS.md` as project instructions. If the client only accepts text, paste the contents. Open a new chat and ask for the **StarLotus guidance check**. Compare the code and rule IDs with the file. Verification checks installation. The chat check tells you whether the model can see the rules.
4. Repeat the trial for your level with the same input you used before installation. Check the result, missed instructions and time to finish. Keep a layer if it solves the intended problem without losing an important constraint. Add further packs individually.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --verify

## Scale back

To step from Level 2 (five packs) to Level 1 (three packs), preview removal of the two extra packs. To return to the immediately previous selection, preview rollback instead. Choose one command. Review the result before repeating it with `--apply --yes`. Verify again and refresh any instructions you pasted manually.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --remove --part execution-efficiency --part verified-execution
    python -B installer/integrate.py --project "../my-project" --rollback

To keep a pack available but change when it applies, see [the mode controls](PACK-CONTROLS.md). Keep required safety checks in place regardless of model size.
