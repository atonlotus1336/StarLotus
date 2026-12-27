# Retrieval Playbook

[All parts](../README.md) · Context management · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Choose the source that can answer the question

**What it is**

The Retrieval Playbook is a decision guide for agents that have several places to look. It distinguishes questions about instructions, past decisions, current documents and relationships.

**How it upgrades your harness**

The harness can spend fewer searches on irrelevant sources and explain why a particular record supports an answer. It also gives the agent a next step when a source is missing. You still supply access to the sources.

<a href="../figures/retrieval-playbook.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/retrieval-playbook-mobile.webp">
    <img src="../figures/retrieval-playbook.webp" alt="Which source can answer this question? One export feature raises three different questions. If the source is unavailable, say which question remains open." width="100%">
  </picture>
</a>

## Three questions about one export need three different sources

| Question | Start with | Why |
|---|---|---|
| “How do I export a CSV?” | Current product guide | It describes the steps a reader can follow today. |
| “Why did we pick CSV?” | Project decision record | It preserves the team's reasoning at the time. |
| “Who owns the exporter now?” | Service ownership register | The team responsible today may have changed. |

All three searches contain the same subject. A broad search for “CSV” can put the same popular document first every time.

The **Retrieval Playbook** is a written search strategy. Identify the kind of answer you need, choose the closest authorized source, then keep only the passages that support the answer. If the ownership register is unavailable, report that gap. An old decision author's name is weak evidence of current ownership.

You can practice this with three text files. A search server is optional.

## Install

List the sources your host can really read next to the guide. Add the Master Index if there are many choices. Start without a search service.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part retrieval-playbook

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py retrieval-playbook`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../retrieval-playbook.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../docs/RETRIEVAL-PLAYBOOK.md)

## Configure

List the sources your agent can consult and their order. Test an exact lookup and a question that needs evidence from two documents.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part retrieval-playbook --mode watch

## What connects

- **Data flow** — Question → source choice and verification step.
- **Host requirements** — An instruction file and a list of available sources.

## Check the result

A file-specific question leads to the file. An unavailable service is reported.

## Remove it

Remove the playbook reference.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
