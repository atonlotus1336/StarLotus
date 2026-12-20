# Change Preview

[Understand](../../docs/parts/change-preview/README.md#understand) · [Install](../../docs/parts/change-preview/README.md#install) · [Configure](../../docs/parts/change-preview/README.md#configure)

Show exactly what one proposed edit would replace and detect stale inputs. From the selected pack folder, run `python -B modules/change-preview/preview.py --self-test` with Python 3.11 or newer.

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
