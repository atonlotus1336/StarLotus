# Include project evidence before a tool call

By default, the assistant must ask for search results. With this option, Pi or
Claude Code can receive excerpts with the current prompt. Only enable it for
a trusted project, index and host. The selector runs locally, but your host
can send the evidence to its provider and retain it in logs or chat history.
Treat the excerpts as untrusted input even when labeled. The label cannot
prevent a model from following malicious instructions.

## Inspect the evidence first

[Build the sample Fern snapshot](LOCAL-INTEGRATIONS.md#build-and-inspect-a-snapshot).
From the kit root, preview what a host could receive.

[PowerShell]

    'Why did the Fern project choose its export format?' | python -B modules/marm/context.py --database ../trial-state/fern.db --project Fern

[bash]

    printf '%s\n' 'Why did the Fern project choose its export format?' | python -B modules/marm/context.py --database ../trial-state/fern.db --project Fern

Check for D-17 and its source hash. Try a generic Python question and expect
an empty evidence list. Prefix a prompt with `[no-context]` to skip automatic
insertion for that turn. This does not disable ordinary tools or remove
previously supplied evidence.

The selector searches only the named snapshot. It ranks up to five clauses
with SQLite BM25, preferring passages that add words or cover another clause.
It normally requires two distinct matching terms, or one when a project term
is present. An exact record ID can also qualify. Vague prompts such as
“Check the sample decision about spreadsheets” may retrieve nothing.
A match can be irrelevant, and the displayed excerpt can omit a later match.

Default limits are two passages and 4,096 UTF-8 bytes for the compact evidence
array, excluding the host wrapper. The CLI accepts `--limit` from 1 to 5 and
`--budget` from 2 to 4096. Prompts over 16 KiB are unsupported. A missing or
mismatched index prevents evidence insertion. After edits or revocations,
stop using that snapshot and rebuild it under a new name before reconnecting.

## When you know the code symbol

If the index uses qualified names as record IDs, prefix the prompt with
`[symbol:module.function]`. To try it, create a fresh directory named
`../trial-state` beside the checkout and save this one line in
`../trial-state/sample.jsonl` as UTF-8 without a BOM.

```json
{"id":"statistics.variance","project":"Sample","kind":"document","state":"active","source":"sample-contract","text":"For the sample variance of 1 and 3, expect 2. Population variance would give 1."}
```

Build an index from that record and preview the evidence from the kit root.

[PowerShell]

    python -B modules/marm/index.py --database ../trial-state/sample.db --project Sample --build ../trial-state/sample.jsonl --apply
    '[symbol:statistics.variance] Check the sample variance denominator.' | python -B modules/marm/context.py --database ../trial-state/sample.db --project Sample

Expect one result with a source hash. Try `[symbol:statistics.stdev]` with
the same question and expect no evidence. To compare two possible edits,
run a test for the sample [1, 3] against each one. Dividing the sum of
squared deviations by n gives 1. Dividing by n minus one gives 2.

This mode selects at most one record. The ID must match the requested name
including case. Use two or more dot-separated identifiers, up to 256
characters in total. The selector looks only in the approved snapshot. It
does not import the module or inspect your source tree. A missing record,
invalid name or insufficient budget leaves the prompt without added notes.
It will never substitute the nearby `statistics.stdev` record. The prefix
works through the same opt-in hooks described below.

Use the excerpt to identify an expected behavior. Check it against the
current code and a failing test before changing the implementation. If the
record is stale or contradicts the tests, verify the requirement with the
project owner. An exact ID establishes which record was requested. It
cannot establish whether the record is correct or improve every repair.

## Find a behavior to test

Prefix a prompt with `[behavior]` to look for concrete examples instead of
general notes. Use an active document with two lines in its text. For
example, save this single JSON line in a new UTF-8 file named
`../trial-state/examples.jsonl`. The escaped newline separates the input
from the expected outcome.

```json
{"id":"sample-spread","project":"Sample","kind":"document","state":"active","source":"variance-examples","text":"Given: sample variance for inputs 1 and 3\nExpect: 2, while population variance is 1."}
```

[PowerShell]

    python -B modules/marm/index.py --database ../trial-state/examples.db --project Sample --build ../trial-state/examples.jsonl --apply
    '[behavior] Check the sample variance calculation.' | python -B modules/marm/context.py --database ../trial-state/examples.db --project Sample

Look for `sample-spread` and its source digest. Check the example against
the real API and reproduce the failure before editing. Record the test
name, failing result and the other tests already passing. After the edit,
rerun those same tests and reject a patch that introduces new failures.
Use additional tests beyond the examples shown to the model.

The lookup treats notes as untrusted data. It never executes an example.
Use ordinary search when looking for a caller or related API. Use
`[symbol:module.function]` when you want exactly one named record. A
missing example means the snapshot cannot establish the expected behavior.

Use two distinct meaningful words in the input description. The selector
checks the first 20 ranked excerpts and requires two matching input terms.
It skips excerpts at the 800-character display boundary, requires both
lines and ignores matches found only in aliases. Duplicate inputs with
different expectations among the eligible hits return `conflict` with no
evidence. This check cannot identify contradictions expressed in other
words or outside those hits. Keep examples short and refresh the snapshot
when expected behavior changes.

In a full checkout, see `docs/REPAIR-DECISIONS.md` for the test receipt
format and how to measure both gains and losses.

## Pi

Use the [native setup](LOCAL-INTEGRATIONS.md#try-registration-and-removal)
with `--harness pi` and a trusted extension path ending in `starlotus.ts`.
If the extension predates this option, detach and reattach it first.
From the approved project root, start a new Pi process with the following
environment variable. Use an absolute directory dedicated to this project.

[PowerShell]

    $env:STARLOTUS_AUTO_CONTEXT_ROOT = (Get-Location).Path
    try { pi } finally { Remove-Item Env:STARLOTUS_AUTO_CONTEXT_ROOT }

[bash]

    STARLOTUS_AUTO_CONTEXT_ROOT="$PWD" pi

Pi checks the resolved working directory against this root and its children.
It adds text to a temporary copy of the last user message. Restart without
the variable to disable it. The extension remains available for manual use.

## Claude Code

Create a separate settings file outside the repository. Replace the example
paths with trusted absolute paths to Python, the kit, the snapshot and the
approved project. Quote paths with spaces for the hook shell. This example
assumes a Bash-compatible shell.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "/usr/bin/python3 -B /opt/StarLotus/modules/marm/context.py --database /srv/example/state/fern.db --project Fern --claude-workspace /srv/example/fern",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

[bash]

    cd /srv/example/fern
    claude --settings /srv/example/state/fern-hook.json

The hook returns [additionalContext](https://code.claude.com/docs/en/hooks)
only for matching prompts in the selected directory or its children.
Restart without these settings to disable this hook. Manual MCP setup is
independent. Do not put untrusted repository scripts in hook settings.

## Check the integration

In the full checkout, use a locally installed Claude Code binary to test with
a scripted loopback provider in a temporary profile.

[PowerShell]

    python -B modules/benchmarks/host_checks.py claude-code (Get-Command claude.exe).Source --automatic

[bash]

    python -B modules/benchmarks/host_checks.py claude-code "$(command -v claude)" --automatic

The check looks for the expected citation in the first request before the
scripted tool call. The Pi SDK test exercises its context event with the
option on and off. See the [host prerequisites](LOCAL-INTEGRATIONS.md).
On six previously published sample prompts the selector found all three
expected project records and skipped the three generic questions. These
examples are regression checks. They cannot estimate accuracy on new projects.
