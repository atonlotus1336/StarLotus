# Retrieval Playbook

[All parts](../README.md) · Context management · **Pack**

Decide when to look in a skill index, memory, a document or a relationship graph.

Start here if the agent searches everything for every question. Decide whether you need a recorded decision, an exact file, a current observation or a link between entities. Ask the narrowest reliable source first. The playbook is a set of instructions someone can follow manually.

## Try it on a small example

**Before** — The agent answers “Which separator is configured?” from an old discussion about preferred file formats.

**Try this** — Give it a decision note saying “prefer commas” and a sample settings file containing a tab separator. Ask what the current sample uses and why commas were once preferred.

**Expected result** — The settings file answers the first question. The note answers the second. The answer can explain both facts without silently substituting one for the other.

**Watch for this** — Remove the settings file. A preference remains available, but the current value is now unknown. Check that the answer says so.

## How to use it

List the sources your host can really read next to the guide. Add the Master Index if there are many choices. Start without a search service.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py retrieval-playbook`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../retrieval-playbook.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../docs/RETRIEVAL-PLAYBOOK.md)

## What connects

- **Data flow** — Question → source choice and verification step.
- **Host requirements** — An instruction file and a list of available sources.

## Check the result

A file-specific question leads to the file. An unavailable service is reported.

## Remove it

Remove the playbook reference.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
