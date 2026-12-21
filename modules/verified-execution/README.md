# Verified Execution

[Understand](../../docs/parts/verified-execution/README.md#understand) · [Install](../../docs/parts/verified-execution/README.md#install) · [Configure](../../docs/parts/verified-execution/README.md#configure)

<a href="../../docs/parts/figures/verified-execution.png">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/verified-execution-mobile.png">
    <img src="../../docs/parts/figures/verified-execution.png" alt="Would this edit pass the rules? The trusted rule requires “Status: ready” and forbids “draft”. Both drafts are checked in memory. The original file stays untouched." width="100%">
  </picture>
</a>

Check a draft against independent text requirements before a write. From the selected pack folder, run `python -B modules/verified-execution/verify.py --self-test` with Python 3.11 or newer.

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
