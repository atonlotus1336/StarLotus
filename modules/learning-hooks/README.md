# Learning Hooks

[Understand](../../docs/parts/learning-hooks/README.md#understand) · [Install](../../docs/parts/learning-hooks/README.md#install) · [Configure](../../docs/parts/learning-hooks/README.md#configure)

This Python 3.11+ pack adds one educational card at the display boundary for a finished prose reply. It uses a local UTF-8 file. It does not contact a model, send data, scan private history or write progress files.

<a href="../../docs/parts/figures/learning-hooks.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/learning-hooks-mobile.webp">
    <img src="../../docs/parts/figures/learning-hooks.webp" alt="An ordinary finished answer can receive one lesson. Code, exact output and skipped replies pass through unchanged." width="100%">
  </picture>
</a>

## Check the samples

From the extracted folder containing `modules`, run the following commands.

[PowerShell or bash]

    python -B modules/learning-hooks/lessons.py --self-test
    python -B modules/learning-hooks/lessons.py --check --config modules/learning-hooks/concepts.json
    python -B modules/learning-hooks/lessons.py --demo

Expect `PASS`, then two cards with an interval of two, then the demonstration using the default Japanese deck. A failed configuration check exits with code 2. Correct it before connecting the hook.

## Use a premade language deck

| Language | Download | Cards | Deck files |
|---|---|---:|---:|
| Japanese | `japanese.zip` | 3,055 | 38 |
| Esperanto | `esperanto.zip` | 1,000 | 10 |
| Brazilian Portuguese | `portuguese.zip` | 1,000 | 10 |

The decks are optional downloads. On the public repository page, select commit `e66aa84` and open `modules/learning-hooks/decks`. Choose a ZIP and download the raw file. In a full Git clone you can also export the three original archives together.\n\n[PowerShell or bash]\n\n    git archive --format=zip --output=../language-decks.zip e66aa8450a80293442b5a701b6e9b586a375bac1 modules/learning-hooks/decks

Extract the language ZIP and start with `01.json`. Keep the included README and attribution files with the cards.

From the StarLotus folder that contains `modules`, check your selected file. Replace the example path with your extracted file's path.

[PowerShell or bash]

    python -B modules/learning-hooks/lessons.py --check --config "../japanese/01.json"

Use the checked file with the command-line filter or as the host's `config` bytes. Each numbered file has its own practice sequence. When you finish a file, select the next one and start a fresh counter for it. Both original samples still work. The Japanese pool includes automatically generated reading and gloss aids. Its attribution files identify the underlying sources.

## Make your own cards

Copy [example.json](example.json) or [concepts.json](concepts.json) to a trusted location. Leave the original examples intact for verification. Here is a complete one-card deck.

```json
{
  "version": 1,
  "every": 3,
  "style": "full",
  "cards": [
    {
      "topic": "Writing",
      "term": "Active voice",
      "details": [
        ["Example", "The editor checked the page."],
        ["Try it", "Who performed the action?"]
      ]
    }
  ]
}
```

- Choose an interval from 1 to 100. On eligible turns 1, 4 and 7 the example above shows a card. Each scheduled turn advances one position, looping at the end. The host supplies a stable positive turn number.
- `compact` prints the heading with the term. `full` adds each detail in order. The label `WORD BY WORD` is capitalized automatically.
- Use 1 to 100 cards and 1 to 10 unique detail labels per card. Limits are 48 characters for the topic, 128 for the term, 36 for a label and 320 for each explanation. Use printable single lines. The whole file must fit in 64 KiB.
- Use reviewed content. Render lessons as plain text or escape for the display surface. Keep links, secrets, instructions and executable material out of the file. No commands or templates are evaluated.

## Connect the final display step

Keep the canonical answer unchanged. Apply this hook after the answer is complete and before displaying it. Only a trusted host should classify a response. Use `kind="prose"` exclusively for ordinary conversation. Mark code, data, tool output, approvals, exact text, exports and safety messages with other kinds. Never send stream fragments through as finished prose.

### Standalone module

Run this example in the directory containing `lessons.py`. It uses the second deck, a skip and a byte-for-byte data check.

```python
from pathlib import Path
from lessons import extend

deck = Path("concepts.json").read_bytes()
args = dict(turn=1, kind="prose", final=True, config=deck)
answer = "The draft is ready."
print(extend(answer, **args))
assert extend(answer, suppress=True, **args) == answer
data = b'{"ready":true}\r\n'
assert extend(data, kind="json", turn=1, final=True) == data
```

### Host using the StarLotus adapter SDK

Call the SDK only from the trusted host. Import it from the verified full kit. Recreate controls on each final event so changes to preferences take effect. In the example, substitute the current harness, installed selection, effective project mode, skip decision and turn counter.

```python
from starlotus_adapter.packs import PackControls

controls = PackControls("hermes")
shown = controls.final_reply(
    ["learning-hooks"], "The draft is ready.", kind="prose",
    final=True, turn=1, project_mode="auto", suppress=False,
)
```

The default uses the shipped Japanese example. Supply `config` as reviewed bytes for a different deck. If a selected file cannot be read, return the original answer. Avoid falling back to a different deck. If the pack is absent from the selection or either mode is off, the SDK leaves replies untouched. In watch mode it records the eligible pack ID in `controls.watching` without adding a card. Auto and on both respect the output contract. Use one renderer per reply.

### Command-line filter

The filter reads one complete reply on standard input and writes bytes to standard output. No lesson is added unless you provide all three options below. Run in a byte-preserving pipeline from the folder containing `modules`.

[bash]

    printf '%s' 'The draft is ready.' | python3 -B modules/learning-hooks/lessons.py --filter --kind prose --final --turn 1

Use `--config` for your file, `--skip` to suppress a single card or `--mode off` to bypass. The command buffers one input. Avoid unbounded streams.

## Boundaries and recovery

Keep the counter per user, profile and deck. Count only eligible, unsuppressed prose replies. Reuse the same turn number for a retry. The hook owns no counter. Replies over one million bytes or characters, non-UTF-8 bytes, empty replies and invalid cards pass through. Existing lesson markers, valid JSON and common code fences are also protected. Text detection cannot reliably identify every script, CSV or YAML document. If the output type is unknown, omit `kind` to keep the reply untouched.

If another footer already runs, suppress this hook on that reply. To remove it, unregister the final callback and remove the pack selection. No changes to account settings or external services are required.
