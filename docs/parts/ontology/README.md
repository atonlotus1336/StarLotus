# Ontology Sidecar

[All parts](../README.md) · Memory and knowledge · **Design only**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Give names and relationships a consistent meaning

**What it is**

The Ontology Sidecar is a design for a map of projects, people, documents and the relationships between them. The map is derived from source records and retains references back to them.

**How it upgrades your harness**

A harness that implements the design can recognize aliases and trace dependencies across documents. When a name changes, you can correct the source and rebuild the map. This entry documents the design only.

<a href="../figures/ontology.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/ontology-mobile.webp">
    <img src="../figures/ontology.webp" alt="Did a rename create a second team? A proposed relationship index keeps the same team ID across names. Both records point to T-04. Keep both sources so the link can be checked." width="100%">
  </picture>
</a>

## What happens when a team changes its name?

“Data” appears in one document and “Data Operations” in another. A keyword search cannot tell whether they describe two teams or one team that changed names.

An **ontology** defines the kinds of things a project tracks and how they can relate. A **sidecar** is an extra index built from existing records. Here is one possible entry.

```text
Team T-04
  Current name    Data Operations
  Former name     Data
  Owns            Import service
  Evidence        Service register, entry 18
```

The stable ID lets a reader follow older references through a rename. If a different team takes ownership, update the service register first and rebuild the index from that evidence. Guessing from similar names could merge unrelated teams.

The separate [Knowledge Graph pack](../knowledge-graph/README.md#understand) implements stable IDs, aliases, relation types and source checks locally. The persistent sidecar described here remains a design.

## Install

This is a design guide. No executable component is available to install. Use the example above to evaluate the idea.

### How to use it

Read the design and model a few links with the MARM example. You need a separate graph builder and source-access rules to make this a live service.

[Integration design](../../../docs/superpowers/specs/2026-09-20-marm-v3-kit-design.md)

## Configure

Sketch the entity types and allowed relationships. Make every link point back to evidence. This design does not provision a graph database.

## What connects

- **Data flow** — Source records → derived nodes, edges and evidence paths.
- **Host requirements** — A readable source collection with stable identifiers and a graph builder.

## Check the result

Rebuild a two-edge path from its source records and check every link has evidence.

## Remove it

Disconnect the derived index. Preserve the original sources.

## Origin

Derived graph in the StarLotus MARM design. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
