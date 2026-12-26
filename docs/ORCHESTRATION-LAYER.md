# How local requests reach tools

The [native installer](LOCAL-INTEGRATIONS.md) gives a selected client access
to an approved project snapshot. The read-only process implements MCP over
stdio. Pi uses its own extension.

## Trace a request

[PowerShell or bash]

    python -B installer/lib/native_demo.py

1. The host creates a project-bound core with an existing SQLite snapshot.
2. A connection checks approval, the configured reference, the handshake,
   the advertised tool names and the bound project.
3. Search returns identifiers, excerpts and source hashes. A relationship
   request follows an ordered predicate list and returns the chain of evidence.
4. Session memory can use a separate SQLite file supplied by the host.
   The demo reopens the core and reads back the record. New cores must connect
   before invoking project tools.
5. The demo removes the temporary registration and checks the original bytes.

## Boundaries

The eight adapters translate normalized events. A bridge can dispatch them
to the same project-bound core. Translation readiness says nothing about a
running client. See the [host evidence](BENCHMARKS.md) and
[installation diagnostics](LLM-OPS-RUNBOOK.md).

A trusted host must bind a worker, its scope and independent acceptance checks
to obtain a verified patch. Review the patch before applying it.
See the [worker transport](../modules/worker-transport/README.md).
Provider accounting records usage reported by the host. It cannot infer
a bill or confirm the use of an external service.
