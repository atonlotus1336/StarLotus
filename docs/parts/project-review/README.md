# Project Review

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Keep the final decision about a file change

**What it is**

Project Review is an interactive local tool for inspecting, approving and undoing one text replacement. It checks the proposal and policy, asks the operator to confirm the specific change and saves the original bytes before writing.

**How it upgrades your harness**

You can separate drafting from approval and recover the previous version if the result is wrong. The tool refuses an undo over later edits. This is useful when you want an explicit checkpoint before an agent's suggestion becomes a real change.

<a href="../figures/project-review.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/project-review-mobile.webp">
    <img src="../figures/project-review.webp" alt="Can I undo a change safely? Start with a proposal to change one status line from draft to ready. A later edit blocks undo so that someone else’s work is preserved." width="100%">
  </picture>
</a>

## Inspect a small edit and restore it

In a temporary folder named `trial` beside the pack root, create `note.txt` containing exactly `Status: draft` followed by a single LF newline. Use UTF-8 without a byte order mark. Save this request there as `change.json`. Its SHA-256 identifies those exact bytes.

```json
{"file":"note.txt","sha256":"063b1d52a49d8edee9d05e58785c12fa6fdb575fc10209fcd28a2c4f50bf2d97","before":"draft","after":"ready"}
```

Use a trusted local folder and a single ordinary UTF-8 file up to 256 KiB. The filename must start with a letter or number and use only ASCII letters, digits, dots, underscores and hyphens. Paths, links, missing or ambiguous matches and stale input are refused.

As the reviewer, save the following independent requirements as `rules.json` in the trial folder. Keep the rule file under your control. A model that supplies both the draft and the answer key could approve its own mistake.

```json
{"file":"note.txt","required":["Status: ready"],"forbidden":["draft"]}
```

From the pack root run the following.

[PowerShell or bash]

    python -B modules/project-review/review.py inspect "../trial" "../trial/change.json" "../trial/rules.json"

Inspect the report before proceeding. If you want to try the change, replace `inspect` with `apply` in the same terminal command. Review the exact text and project path, then enter the requested action and ID prefix yourself. Press Enter to cancel. Keep the full ID printed on success. To restore, run `python -B modules/project-review/review.py undo "../trial" FULL_ID` and check the contents again before confirming. Any later edit blocks restoration.

Close other editors first. A concurrent writer can still race the final check. Use ordinary user-owned files without special permissions. Backups and receipts remain in `~/.starlotus/reviews/FULL_ID` after removal. Keep them private. The same exact change and policy cannot reuse a saved ID. After interruption, inspect the receipt, backup and current file before retrying. The prompt is a local workflow safeguard. Other programs with the same account permissions can write outside this tool.

## Install

Before proposing an edit, use [Project Extensions](../project-extensions/README.md#understand) to find missing pages, unresolved jumps or duplicate JSON keys.

Use desk.py for a persistent queue with local Apply, Dismiss and Undo controls. The optional Hermes web sidebar shows pending proposals and cannot approve them. Try the [queue walkthrough](../../CONNECTED.md#1-review-a-real-proposal-on-a-test-file).

Choose this pack from the StarLotus checkout. From the directory containing installer, preview the project change.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part project-review

Check the project path and proposed files. Append `--apply --yes` to the same command to install. Keep the reported `pack_folder` path. From the selected pack folder, run `python -B modules/project-review/review.py --self-test` with Python 3.11 or newer.

For a standalone ZIP use `python -B installer/parts.py project-review --output "../project-review.zip" --apply --yes`. Extract it and open `starlotus-parts/START.md`. Export alone leaves your host unchanged.

## Configure

Project guidance starts in `auto` when the assistant reads its instruction file. The local tool requires an explicit call. A mode change affects the rule and does not block a direct command.

Use `python -B installer/integrate.py --project "../my-project" --part project-review --mode watch` in the checkout. Review the preview, then append `--apply --yes`. Use `auto` for relevant requests, `on` for every eligible turn, `watch` to report matches, `off` to disable the rule or `reset` to inherit defaults.

## Check the result

A cancelled edit leaves the file untouched. Undo restores the original bytes and refuses later edits. See the [tool instructions](../../../modules/project-review/README.md).

## Remove it

Preview `python -B installer/integrate.py --project "../my-project" --part project-review --remove`. Repeat with `--apply --yes` after checking the preview. Remove the project rule and any separate host binding. Preserve your files and recovery records.
