# MARM Retrieval

[All parts](../README.md) · Memory and knowledge · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Find evidence even when the answer spans several records

**What it is**

MARM is a retrieval tool that chooses how to look for an answer in supplied project records. It supports exact identifiers, words and aliases, document sections and short chains of recorded relationships. A host can also supply a semantic ranker.

**How it upgrades your harness**

An agent can answer questions that a single keyword match would miss and show the source for each link. If one link is absent, you can see where the evidence ends. Use MARM when you already have records and need better ways to query them.

<a href="../figures/marm.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/marm-mobile.webp">
    <img src="../figures/marm.webp" alt="Fern uses the Import service according to G1. G2 names the Data team as its owner. Both records are needed to support the answer." width="100%">
  </picture>
</a>

## Who owns the service that Fern depends on?

No single note answers the question. One record says the Fern project uses the Import service. Another says the Data team owns Import. You have to follow both links.

```
Fern ──uses──▶ Import service ──owned by──▶ Data team
       G1                         G2
```

**MARM** chooses where to look for evidence. Try these questions on the same four records.

| What you have | How to look it up |
|---|---|
| A decision ID such as D-17 | Find the exact record. |
| A paraphrase of the decision | Search by meaning. |
| A reference to section 2 | Read that section of the document. |
| The project name | Follow one relationship to its service. |
| A question about the service owner | Follow both relationships and keep both sources. |

Run the [five questions](../examples/marm.md) locally. The included tool reads a project file and returns the records supporting each answer. Remove G2 from a copy and the ownership path disappears. That tells you exactly which fact needs checking.

To connect a document match to typed relationships and aliases, select the additional Knowledge Graph pack. It includes MARM.

## Install

For changing text and Markdown files, connect.py refreshes approved records on each question and cites source lines. Explicit @link entries connect related facts. Try [a two-step search](../../CONNECTED.md#2-search-current-notes).

Choose just MARM from the StarLotus checkout. Preview in PowerShell or bash and append `--apply --yes` to install. Use `python3` on systems where that is your Python command.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part marm

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py marm`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../marm.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Worked example](../examples/marm.md) · [Integration design](../../../docs/superpowers/specs/2026-09-20-marm-v3-kit-design.md)

## Configure

From the folder reported as `pack_folder`, run `python -B modules/marm/marm.py modules/marm/example.json "Which team owns the service used by Fern?" --project Fern --start Fern --predicate uses --predicate owned_by`. The extracted ZIP has the same layout. Keep your own JSON file outside the installed pack.

Project instructions start in `auto`. Change the rule from the checkout with `python -B installer/integrate.py --project "../my-project" --part marm --mode watch`. Review the preview and append `--apply --yes`. Use `off` to disable or `reset` to inherit defaults.

## What connects

Hosts that read the project instructions get the rule immediately. Hosts with tool access can use the [Python utility and input format](../../../modules/marm/README.md). Local matching uses keywords and curated paraphrases. An optional ranker can supply semantic results. A host needs to pass its mode to the tool. The pack starts no servers and reads no existing memory store on its own.

## Check the result

The example returns G1 and G2 in order, with a source for each. Delete G2 in a test copy. The same query should report `no_match`.

## Remove it

Preview `python -B installer/integrate.py --project "../my-project" --remove --part marm`. Add `--apply --yes` after review. Remove any separate host binding and preserve your own evidence files.

## Origin

StarLotus retrieval design inspired by Lyellr88/marm-memory. No upstream server dependency. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
