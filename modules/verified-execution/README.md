# Verified Execution

[Understand](../../docs/parts/verified-execution/README.md#understand) · [Install](../../docs/parts/verified-execution/README.md#install) · [Configure](../../docs/parts/verified-execution/README.md#configure)

<a href="../../docs/parts/figures/verified-execution.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/verified-execution-mobile.webp">
    <img src="../../docs/parts/figures/verified-execution.webp" alt="Would this edit pass the rules? The trusted rule requires “Status: ready” and forbids “draft”. Both drafts are checked in memory. The original file stays untouched." width="100%">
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

## Verify a complete file

Use a request with `file`, the current `sha256` and `content` containing the
entire new text. Omit `before` and `after`. A complete draft requires at least
one structured validator in the independent policy. For example, to preserve
a plain top-level Python function with two required parameters, use this policy.

```json
{"file":"maths.py","required":[],"forbidden":[],"validators":{"functions":{"plus":["x","y"]}}}
```

The check compiles the draft without running it and inspects its syntax tree.
It rejects syntax errors, missing or repeated definitions, changed parameter
names, defaults, decorators and async definitions. It accepts only simple
positional-or-keyword parameter lists. This checks the declaration. A correct
declaration can still have an incorrect body or be reassigned later. Run
trusted functional tests separately before accepting a change.

For JSON, `"validators":{"fields":{"port":[1024,65535],"enabled":true}}`
checks the two values and rejects duplicate keys. Full drafts have the same
single-file scope as replacements. The worker also limits the encoded request
to 256 KiB. Neither validation nor a returned review ID writes the file.
