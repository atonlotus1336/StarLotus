# Session Continuity

[All parts](../README.md) · Memory and knowledge · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## How do I pick up the same task in another assistant?

**What it is**

Session Continuity gives the next assistant a short, approved record of one unfinished task. It carries the original goal, limits, completed work, evidence references, open decisions and proposed next step. A connected host creates the summary automatically from those fields when you pause.

**How it upgrades your harness**

Imagine checking a comic caption in one assistant and continuing in another. The first assistant already checked spelling. It still needs your answer about publishing. The second assistant can pick up the lettering check without repeating the spelling review or treating publication as approved. If someone replaced the draft, the handoff pauses until the sender checks the new version.

<a href="../figures/session-continuity.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/session-continuity-mobile.webp">
    <img src="../figures/session-continuity.webp" alt="One assistant saves a scoped task. The next checks the draft before resuming. Permission to publish stays with the owner." width="100%">
  </picture>
</a>

### What travels with the task?

| The next assistant gets | What stays with the original host |
| --- | --- |
| The agreed task and limits | The private conversation and session ID |
| A short account of completed work | Tool output and raw files |
| Evidence labels and fingerprints | Responsibility for providing authorized files |
| Open questions and a suggested next step | Permission to publish, edit or start workers |

Memory Digest helps a new session recall recent context. Choose Session Continuity when you want to resume a specific task using the same evidence. You can install it independently.

### Try it without connecting an account

From the extracted folder containing `modules`, run both examples. They use a temporary database and sample data. No live assistant receives a message.

[PowerShell or bash]

    python -B modules/session-continuity/continuity.py --demo resume
    python -B modules/session-continuity/continuity.py --demo changed

The first result shows `claimed`, the pending publication question and an empty permissions list. In the second example the draft changed. The result is `hold` with `evidence_changed`. No task summary is released.

## Install

The optional [Profile Manager pack](../profile-manager/README.md#understand) separates session notes and available tools when the active role changes.

From the repository home page choose **Code**, then **Download ZIP**. Extract the files. Open a terminal in the folder containing `installer` and replace the project path in this preview.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --harness codex --harness hermes --part session-continuity

Review the proposed files. Repeat with `--apply --yes` to add the pack. For other assistants, choose the harnesses you use. A standalone export also works for the examples.

## Configure

The installed guidance defaults to `auto`. A host must connect the pause and resume events before real handoffs work. Follow the [host setup guide](../../../modules/session-continuity/README.md). Both assistants need access through a trusted host on one machine. Each receives only the fields approved for that task.

Use `--mode watch` with the integration command to observe matches without saving anything or `--mode off` to disable it. Keep the host's selected mode in sync.

## Check the result

Resume once, then try the same revision again. A stale revision must stop. If the draft changed, ask the sender to recall the handoff, review the new draft and send a new revision. The pack never starts a worker.

## Remove it

Stop the host callbacks. Preview the same integration command with `--remove` and apply after review. The host retains the private records until you handle them under your own retention policy.
