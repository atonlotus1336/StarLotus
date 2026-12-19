# MARM Retrieval

[All parts](../README.md) · Memory and knowledge · **Paper exercise**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Choose exact, semantic, document, relationship or multi-hop retrieval. Preserve source ranking and explain where results came from.

MARM is the name of the retrieval design used in this exercise. A multi-hop lookup follows two or more recorded links. Use this exercise to understand why a single similarity search can miss an answer. Match a question to one of five routes. An identifier calls for an exact lookup. A paraphrase calls for meaning. A passage calls for a document. Ownership may require one relationship or a chain of relationships.

## Try it on a small example

**Before** — Searching for “Who owns Fern?” returns the project overview. The owner is recorded against a service with a different name.

**Try this** — Open the [five-question exercise](../examples/marm.md). Follow Fern to its Import service, then follow that service to its owner. Write down the evidence identifier for each step.

**Expected result** — The answer names the Data team and cites both G1 and G2. The separate question about a CSV header uses the import guide instead.

**Watch for this** — Cover G2. You can still identify the service. You can no longer identify its owner from this evidence. A plausible team name is insufficient.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part marm

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual example. You can also download just the files using the ZIP instructions below.

### How to use it

Start with the supplied paper exercise. No database or model is required. The links below describe dependencies for the proposed live version. This pack does not install a retrieval engine.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py marm`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../marm.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Worked example](../examples/marm.md) · [Integration design](../../../docs/superpowers/specs/2026-09-20-marm-v3-kit-design.md)

## Configure

Replace the sample questions with one question per retrieval route. Record the expected source and compare the evidence returned. This exercise has no live search settings.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part marm --mode watch

## What connects

- **Data flow** — Question and scope → selected route, ranked evidence and citations.
- **Host requirements** — The exercise needs only the example text. A live system needs a document source and an index of links between records.
- **Proposed live system** — [MemoryWeaver](../memoryweaver/README.md), [RAG Orchestrator](../rag-orchestrator/README.md), [Ontology Sidecar](../ontology/README.md)

## Check the result

On paper, compare each answer with the exercise table. With G2 covered, you should be able to name the service but leave its owner unknown.

## Remove it

The exercise changes no settings. Close the example or remove your copy. If you separately connected a live search service, restore your earlier search settings.

## Origin

StarLotus retrieval design inspired by Lyellr88/marm-memory. No upstream server dependency. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
