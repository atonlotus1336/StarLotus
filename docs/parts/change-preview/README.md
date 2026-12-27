# Change Preview

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## See the exact edit an agent is proposing

**What it is**

Change Preview is a read-only comparison tool for a single text file. It shows the original and replacement text, the location and the fingerprints of the input and proposed result.

**How it upgrades your harness**

You can see what the agent intends to replace and detect a proposal based on an older version. This gives people and tools a common reference for review without granting permission to change the file.

<a href="../figures/change-preview.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/change-preview-mobile.webp">
    <img src="../figures/change-preview.webp" alt="Exactly what would change? The request names note.txt and the version that was reviewed. If the file changed or the match is ambiguous, stop and request a fresh preview." width="100%">
  </picture>
</a>

## Compare a status update

In a temporary folder named `trial` beside the pack root, create `note.txt` containing exactly `Status: draft` followed by a single LF newline. Use UTF-8 without a byte order mark. Save this request there as `change.json`. Its SHA-256 identifies those exact bytes.

```json
{"file":"note.txt","sha256":"063b1d52a49d8edee9d05e58785c12fa6fdb575fc10209fcd28a2c4f50bf2d97","before":"draft","after":"ready"}
```

Use a trusted local folder and a single ordinary UTF-8 file up to 256 KiB. The filename must start with a letter or number and use only ASCII letters, digits, dots, underscores and hyphens. Paths, links, missing or ambiguous matches and stale input are refused.

From the pack root run the following.

[PowerShell or bash]

    python -B modules/change-preview/preview.py "../trial" "../trial/change.json"

The comparison reports line 1, the two words and both file fingerprints. Edit the source and run again. The old request should fail.

## Install

Choose this pack from the StarLotus checkout. From the directory containing installer, preview the project change.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part change-preview

Check the project path and proposed files. Append `--apply --yes` to the same command to install. Keep the reported `pack_folder` path. From the selected pack folder, run `python -B modules/change-preview/preview.py --self-test` with Python 3.11 or newer.

For a standalone ZIP use `python -B installer/parts.py change-preview --output "../change-preview.zip" --apply --yes`. Extract it and open `starlotus-parts/START.md`. Export alone leaves your host unchanged.

## Configure

Project guidance starts in `auto` when the assistant reads its instruction file. The local tool requires an explicit call. A mode change affects the rule and does not block a direct command.

Use `python -B installer/integrate.py --project "../my-project" --part change-preview --mode watch` in the checkout. Review the preview, then append `--apply --yes`. Use `auto` for relevant requests, `on` for every eligible turn, `watch` to report matches, `off` to disable the rule or `reset` to inherit defaults.

## Check the result

A changed source fingerprint must invalidate the comparison. See the [tool instructions](../../../modules/change-preview/README.md).

## Remove it

Preview `python -B installer/integrate.py --project "../my-project" --part change-preview --remove`. Repeat with `--apply --yes` after checking the preview. Remove the project rule and any separate host binding. Preserve your files and recovery records.
