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
