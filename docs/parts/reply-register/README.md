# Reply Register Router

[All parts](../README.md) · Adaptive communication · **Pack**

Select a concise answer, explanation, procedure, document or editing style.

A register is the style of one reply. In Auto the built-in router examines the first 2,048 characters of the trimmed prompt using English patterns. The first matching rule wins. The SDK uses local rules without calling another model. A custom integration can supply its own classifier.

## Which rule wins?

Saved Off and unreadable preferences suppress hints. An explicit register at the start of an enabled turn takes priority over automatic selection. Leading phrases such as “one word” and “briefly” can also request shorter replies.

| Auto checks in order | Example | Selected guidance |
|---|---|---|
| 1. Procedure | How do I install this? | Strict steps |
| 2. Document | Draft a report | Flavored technical prose |
| 3. Editing | Humanize this paragraph | Humanizer |
| 4. Explanation | Why did this happen? | Plain sentences |
| 5. Short confirmation | Is it ready? | Caveman Ultra |
| 6. Status or continuation | Quick update | Caveman Full |
| 7. No match | Inspect the import logs | Caveman Lite |

Watch mode reports what Auto would have chosen while using Lite. A one-turn override leaves the saved preference intact.

## Try it on a small example

**Before** — “Humanize these instructions” contains two requests. Without an explicit priority it is unclear whether to rewrite the voice or preserve procedural structure.

**Try this** — Try “Humanize these instructions” in Auto. Then start the same request with `/register humanize`. Check which register the router returns for each turn.

**Expected result** — The word “instructions” selects Strict because procedure matching comes first. The explicit override selects Humanizer. The next ordinary turn returns to the saved setting.

**Watch for this** — The letters STE alone do not select a writing standard. Use `/register steps` for procedures or `/register doc` for reports. An explicit Off setting prevents even a one-turn override until re-enabled.

## How to use it

Choose the router alone for built-in hints. Follow the communication guide for the command line and preferences. Use the bundle if you also want the complete writing and editing skills.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py reply-register`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../reply-register.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Bundle guide](../adaptive-communication/README.md) · [Technical guide](../../../modules/adaptive-communication/README.md)

## What connects

- **Data flow** — User message and settings to a per-turn hint.
- **Host requirements** — Python 3.11+ and a per-turn context hook or prompt wrapper.
- **Optional companions** — [Writing Standard](../writing-standard/README.md), [Caveman](../caveman/README.md), [Humanizer](../humanizer/README.md)

## Check the result

Run verify.py with Python 3.11 or later. Off must return an empty hint.

## Remove it

Set the mode to off and disconnect the host callback.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
