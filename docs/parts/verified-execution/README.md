# Verified Execution

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Stop an unacceptable draft before it reaches a file

**What it is**

Verified Execution is a read-only check for one proposed text replacement. It constructs the resulting file in memory and checks it against required and forbidden phrases from a separately supplied policy.

**How it upgrades your harness**

Your harness can reject a bad draft while the original is intact. The agent gets a specific reason to revise it before asking for approval. These literal checks work best for precise requirements and cannot establish that a program behaves correctly.

<a href="../figures/verified-execution.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/verified-execution-mobile.webp">
    <img src="../figures/verified-execution.webp" alt="Would this edit pass the rules? The trusted rule requires “Status: ready” and forbids “draft”. Both drafts are checked in memory. The original file stays untouched." width="100%">
  </picture>
</a>

## Catch a missing status before approval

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

    python -B modules/verified-execution/verify.py "../trial" "../trial/change.json" "../trial/rules.json"

The valid draft passes. Change only the replacement in the request to `waiting`. The required phrase is now missing and the check fails. Both runs leave note.txt untouched.

## Install

For repeated checks of the same file, [Performance Runtime](../performance-runtime/README.md#understand) can keep this checker ready and stop it on stale inputs.

The reusable worker checks up to three drafts per request. Python, JSON field and local label validators can reject a draft before review. Try the [worker](../../CONNECTED.md#3-check-multiple-proposals-without-applying-them) and [validator SDK](../../CONNECTED.md#4-write-project-validators).

Choose this pack from the StarLotus checkout. From the directory containing installer, preview the project change.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part verified-execution

Check the project path and proposed files. Append `--apply --yes` to the same command to install. Keep the reported `pack_folder` path. From the selected pack folder, run `python -B modules/verified-execution/verify.py --self-test` with Python 3.11 or newer.

For a standalone ZIP use `python -B installer/parts.py verified-execution --output "../verified-execution.zip" --apply --yes`. Extract it and open `starlotus-parts/START.md`. Export alone leaves your host unchanged.

## Configure

Project guidance starts in `auto` when the assistant reads its instruction file. The local tool requires an explicit call. A mode change affects the rule and does not block a direct command.

Use `python -B installer/integrate.py --project "../my-project" --part verified-execution --mode watch` in the checkout. Review the preview, then append `--apply --yes`. Use `auto` for relevant requests, `on` for every eligible turn, `watch` to report matches, `off` to disable the rule or `reset` to inherit defaults.

## Check the result

A draft missing the required wording must fail without changing the file. See the [tool instructions](../../../modules/verified-execution/README.md).

## Remove it

Preview `python -B installer/integrate.py --project "../my-project" --part verified-execution --remove`. Repeat with `--apply --yes` after checking the preview. Remove the project rule and any separate host binding. Preserve your files and recovery records.
