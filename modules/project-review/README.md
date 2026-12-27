# Project Review

[Understand](../../docs/parts/project-review/README.md#understand) · [Install](../../docs/parts/project-review/README.md#install) · [Configure](../../docs/parts/project-review/README.md#configure)

<a href="../../docs/parts/figures/project-review.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/project-review-mobile.webp">
    <img src="../../docs/parts/figures/project-review.webp" alt="Can I undo a change safely? Start with a proposal to change one status line from draft to ready. A later edit blocks undo so that someone else’s work is preserved." width="100%">
  </picture>
</a>

Require a human decision and preserve a verified backup for a text change. From the selected pack folder, run `python -B modules/project-review/review.py --self-test` with Python 3.11 or newer.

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
