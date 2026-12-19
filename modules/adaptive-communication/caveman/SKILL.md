---
name: caveman
description: Compress replies when asked for Caveman Lite, Full or Ultra.
---

# Caveman

Use the selected level for conversational replies only. Never remove a requested detail or an uncertainty that changes a decision. Preserve warnings, authorization questions, commands, evidence and required output formats. Use complete steps for procedures.

| Level | Rule | Example |
|---|---|---|
| Lite (tight) | Lead with the result in complete sentences. Drop filler and repeated setup. | The build passed. Two tests still need Windows. |
| Full (terse) | Keep the result and any outstanding action. Short phrases are fine. | Build passed. Two Windows tests pending. |
| Ultra | Give a one-line answer if the request allows it. | Passed except for two pending Windows tests. |

Test with a partially verified deployment. A short answer must still identify what remains unverified.

Original StarLotus guidance inspired by [Caveman](https://github.com/JuliusBrussee/caveman).
