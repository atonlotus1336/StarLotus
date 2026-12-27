# Writing Standard

[All parts](../README.md) · Cognitive enhancement · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Make technical instructions consistent and usable

**What it is**

The Writing Standard is a guide for technical prose, especially manuals and procedures. It covers vocabulary, the order of actions and how to describe a result the reader can verify. An optional linter can flag selected issues.

**How it upgrades your harness**

Different agents can write instructions that use the same names for controls and give readers a clear starting point. This helps when people need to follow a procedure without asking the author for clarification.

<a href="../figures/writing-standard.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/writing-standard-mobile.webp">
    <img src="../figures/writing-standard.webp" alt="Is it safe to restart the app? Turn “restart as necessary” into a procedure a reader can follow. Name the control, give one action per step and state when to stop." width="100%">
  </picture>
</a>

## Could someone follow these directions while the screen is frozen?

> “After ensuring the appropriate recovery options have been configured, the application may be restarted as necessary.”

A reader still has to guess what to check, which button to press and whether their work is safe. **Writing Standard** applies rules drawn from Simplified Technical English (STE) to make instructions easier to follow.

### Strict mode for an operating procedure

If the application has a recovery screen, the procedure could read like this.

1. Open **Recovery**.
2. Check the time of the latest saved copy.
3. If the copy is missing, stop and contact support.
4. Otherwise, select **Restart**.

Each step gives one action. The stop condition comes before the restart. Strict favors active voice, consistent names and instructions of at most 20 words.

### Flavored mode for a report

“The application stopped responding during export. Support confirmed that the recovery copy contained the latest changes.”

Reports can use a wider vocabulary and sentences up to 25 words. A checker can flag long sentences. A person still needs to verify the screen labels and sequence.

## Install

Open the writing skill for the detailed rules. Use the checker separately when desired. In Adaptive Communication, start a prompt with `/register steps` for Strict or `/register doc` for Flavored.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part writing-standard

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py writing-standard`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../writing-standard.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Detailed writing rules](../../../modules/writing-standard/writing-standard.SKILL.md) · [Technical guide](../../../modules/writing-standard/README.md)

## Configure

Choose Strict for instructions or Flavored for technical prose. Record the terms that must stay consistent. Check a sample before applying the rules to a manual.

This setting changes project guidance. The reply router has its own Watch setting that still sends a Lite hint. Project `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part writing-standard --mode watch

## What connects

- **Data flow** — Draft → clearer prose and lint findings.
- **Host requirements** — Markdown. Python for the optional linter.

## Check the result

Run the linter on one deliberately vague paragraph and a corrected version.

## Remove it

Unlink the skill and any lint step.

## Origin

StarLotus writing guidance inspired by Simplified Technical English. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
