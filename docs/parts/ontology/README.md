# Ontology Sidecar

[All parts](../README.md) · Memory and knowledge · **Design only**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Trace links between people, projects, decisions and documents without creating a second authority for facts.

Choose this design when the hard question is how records relate. A sidecar is a secondary index built from the original sources. Give each entity a stable identifier. Store a relationship with a pointer to the record that supports it. Rebuild the index when the source changes.

## Try it on a small example

**Before** — Two projects use the display name “Import”. A name search assigns both to the same owner.

**Try this** — Sketch three boxes for Fern, service A and the Data team. Draw “uses” and “owned by” arrows. Label each arrow with its source record. Add a second service called Import with a different identifier.

**Expected result** — The path from Fern still reaches only service A and the team named by that record. You can explain each hop and point to its supporting source.

**Watch for this** — Remove the ownership record and redraw the graph. The unsupported edge should disappear. Preserve the original records so an index error can be repaired.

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
