# Humanizer

[All parts](../README.md) · Adaptive communication · **Pack**

Edit prose for natural voice without changing facts or certainty.

Choose Humanizer when the facts are already right but the prose sounds impersonal or repetitive. Identify the reader and the speaker first. Keep numbers, quoted text, attribution, promises and uncertainty intact. Replace vague phrasing with a concrete subject and verb.

## Try it on a small example

**Before** — “It is anticipated that the team may be in a position to deliver the two samples by Friday.” A rushed rewrite could accidentally promise a date.

**Try this** — Ask for a short update to a colleague. Require the same speaker, quantity and degree of certainty. Compare the proposed sentence with the draft before using it.

**Expected result** — “The team may deliver both samples by Friday.” This keeps the estimate and quantity. “We will deliver on Friday” changes the speaker and turns the estimate into a commitment.

**Watch for this** — Watch for newly invented motives, anecdotes or certainty. Keep quotations verbatim. For a safety procedure, check the required actions and warnings after any edit.

## How to use it

Use the skill as a standalone editing instruction. In a connected router, begin a single request with `/register humanize`. Include the text and name the intended audience.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py humanizer`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../humanizer.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/adaptive-communication/humanizer/SKILL.md)

## What connects

- **Data flow** — Draft or request to revised prose.
- **Host requirements** — A client that reads Markdown.

## Check the result

Edit a forecast. Confirm the result remains uncertain.

## Remove it

Remove the skill pointer.

## Origin

Original StarLotus guidance. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
