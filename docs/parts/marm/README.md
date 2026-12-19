# MARM Retrieval

[All parts](../README.md) · Memory and knowledge · **Paper exercise**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Who owns the service that Fern depends on?

No single note answers the question. One record says the Fern project uses the Import service. Another says the Data team owns Import. You have to follow both links.

```
Fern ──uses──▶ Import service ──owned by──▶ Data team
       G1                         G2
```

**MARM** is a retrieval design you can explore on paper. The interesting choice is how to search. The exercise gives you five questions about the same project.

| What you have | How to look it up |
|---|---|
| A decision ID such as D-17 | Find the exact record. |
| A paraphrase of the decision | Search by meaning. |
| A reference to section 2 | Read that section of the document. |
| The project name | Follow one relationship to its service. |
| A question about the service owner | Follow both relationships and keep both sources. |

Cover G2 with your hand. You can still name the service. You can no longer establish its owner. That is the failure a good retrieval system should expose.

The [five-question exercise](../examples/marm.md) includes the evidence and answers. No database or running search engine comes with it.

## Install

Start with the supplied paper exercise. No database or model is required. The links below describe dependencies for the proposed live version. This pack does not install a retrieval engine.

### Add the paper exercise to your project

This adds the exercise and a reminder about choosing sources. It cannot start a search service. Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part marm

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py marm`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../marm.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Worked example](../examples/marm.md) · [Integration design](../../../docs/superpowers/specs/2026-09-20-marm-v3-kit-design.md)

## Configure

Replace the sample questions with one question per retrieval route. Record the expected source and compare the evidence returned. This exercise has no live search settings.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
