# Knowledge Graph

[Understand](../../docs/parts/knowledge-graph/README.md#understand) · [Install](../../docs/parts/knowledge-graph/README.md#install) · [Configure](../../docs/parts/knowledge-graph/README.md#configure)

For longer paths, [build a project index](../../docs/LOCAL-INTEGRATIONS.md#build-and-inspect-a-snapshot)
and use `modules/marm/index.py` with `--path`, a starting node and up to 12 ordered predicates.
This mode returns complete directed paths with evidence. The original JSON traversal below remains available.

Ask a question about a document and follow up to three relationships through existing MARM records. The result is a cited chain your assistant can inspect. Each run builds a fresh index in memory. It leaves the source files unchanged.

<a href="../../docs/parts/figures/knowledge-graph.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/knowledge-graph-mobile.webp">
    <img src="../../docs/parts/figures/knowledge-graph.webp" alt="Handbook line 1 connects order exports to Fern. G1 links Fern to Import. G2 identifies the owner. Team T-04 supplies the current name." width="100%">
  </picture>
</a>

## Try the supplied project

From your desktop, open the extracted folder containing `modules`. On Windows, click the address bar, type `powershell` and press Enter. On macOS or Linux, open a terminal in that folder. Use Python 3.11 or later. The command below spells out every input behind the complete demo.

[PowerShell or bash]

    python -B modules/knowledge-graph/graph.py --project Fern --ontology modules/knowledge-graph/ontology.json --records modules/marm/example.json --file handbook.md --question "Who owns the service behind order exports?" --topic "order exports" --predicate uses --predicate owned_by

Open [the handbook](handbook.md), [the ontology](ontology.json) and [the records](../marm/example.json). Compare the original team name in G2 with the current name in T-04. To test both the complete and broken chain without changing a file, use `--self-test` alone.

## Set up one project

1. Create a private folder outside the kit. Copy the three sample files there as templates. Replace every example with approved project information before using the result. Keep a backup of the originals.
2. Use the same `project` in the ontology, records, each record and the command. Give each entity a stable ID, current name, type and source. List previous names under `aliases`. Two entities cannot share the same name or alias.
3. In `relations`, define the subject and object types for each predicate using `from` and `to`. Cite the rule. This describes which links are possible. A separate active record must establish each actual link.
4. Put links in the MARM records file. Each needs an ID, project, source, text, `kind` set to `link`, `state` set to `active`, a subject, predicate and object. Use IDs, names or registered aliases. A retired record cannot support an answer.
5. Map each selected filename to one entity in `documents`. Pass its plain name with `--file` for each local document beside the ontology. Only use files about that entity. Split a mixed document first or attach individual MARM document records with an `entity` field. Unbound MARM documents cannot establish a starting point.
6. Set the question and choose one to three `--predicate` values in order. To narrow the search, add `--topic` with a phrase found in both the question and the passage. MARM uses words and labels to rank passages. Review the actual text before acting.

Do not accept arbitrary file selections from an untrusted prompt. Explicitly authorize each input. The project label checks consistency. It cannot grant access. Use plain UTF-8 files of at most 128 KiB each, up to 24 selected local text files and 2,000 combined active passages and links. Keep printed passages private.

## Connect a retrieval service

Retrieval-augmented generation (RAG) supplies passages for an assistant to read before answering. Local files work offline. An existing service can also supply an authorized response for this specific question. Export it as JSON and pass its path with `--rag` alongside the project, ontology, records, question and predicates. Omit `--file` if the response supplies all the passages.

```json
{
  "project": "Fern",
  "question": "Who owns the service behind order exports?",
  "status": "ok",
  "missing_sources": [],
  "records": [
    {
      "project": "Fern",
      "id": "R-2",
      "kind": "document",
      "state": "active",
      "entity": "P-17",
      "source": "Order guide, page 5",
      "text": "Order exports run in Fern."
    }
  ]
}
```

For an in-process host, call `graph.answer(schema, data, project, question, predicates, rag=reader)`. The host supplies `reader(project, question)` and returns the object above. The host must enforce access checks, freshness and timeouts. Do not put credentials in the graph. The pack never starts a gateway. Retrieved passages cannot supply ownership links.

Report incomplete searches with `status` set to `partial` or `unavailable` and list the missing collections in `missing_sources`. An unavailable response must have an empty records list. A timeout or connection failure also prevents a final answer. Keep cited passages for review and rerun when the source returns.

## Read the result

| Status | Meaning |
| --- | --- |
| `ok` | Inspect the final entity, matching passages, original link IDs and cited rules. |
| `missing_document` | No selected passage supports a starting entity. |
| `missing_link` | Read the verified prefix and the missing predicate in `gap`. |
| `ambiguous` | Multiple starting entities, conflicting targets or more than five matches require a narrower query. |
| `cycle` | The chain would revisit an entity. Check the records. |
| `partial` | A requested collection could not be checked. Review `missing_sources`. |
| `off` or `watch` | No project inputs are read. |

The command returns 0 for a complete answer or inactive mode, 1 for an evidence gap and 2 for invalid inputs. Run tests on disposable data. Installing the pack does not connect a private account or index a folder.
