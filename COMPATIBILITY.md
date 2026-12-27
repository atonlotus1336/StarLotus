# Compatibility by host capability

Start from the interface your application exposes. A client can adopt part of the kit even when no named adapter exists.

| Host capability | Useful parts | Proof to look for |
|---|---|---|
| Reads instructions | Constitution, Master Index, ICM, reasoning guides | The sample produces the expected decision. |
| Runs local Python | MemoryWeaver, Recipe Miner, Practice Loop | A disposable store or draft works offline. |
| Pre-execution hook | Advisory command review | Confirm an actual denied operation never reaches the executor. |
| Hermes and hosted MOA | MCP registry search | A real registry call returned a citation. Command enforcement is unsupported. |
| Emits a session-start event | Memory Digest | A test entry appears once and a missing digest is harmless. |
| Calls MCP tools | MemoryWeaver with its MCP extra | A scoped query returns the sample record. |
| Connects to a workflow or API | n8n templates, Messaging Bridge | A local test succeeds with external delivery disabled. |
| Implements the shared protocol | Adapter SDK, orchestration core, token controls | Provider-free conformance passes before live integration. |
| Owns workers and review permissions | Prime + OMP, Orca, Herdr | Host-specific execution and review each pass independent checks. |

[Reference adapters](modules/adapters/README.md) exist for Hermes, Codex, Claude Code, Cursor, Pi, OpenCode, MOA and Antigravity. A generic connection describes a client. It does not prove any native hook works. Start a new integration with the [SDK](modules/adapter-sdk/README.md) and [conformance kit](modules/conformance-kit/README.md).

## What ships

The 52 entries include 27 exports with code, 10 guidance or example exports, 12 full-kit components and 3 external or design entries. The 27 include Prime/OMP contract utilities and n8n templates. A script in an export does not imply a working host connection.

The eight adapter entries include six request translators, Hermes profile checks and Cursor hook scripts. Native registration, host approval and a successful live call are separate checks.

The orchestration core evaluates policy in memory and can read its catalog, persist session memory and call bound local tools. Worker execution and external review need host callbacks. A provider-free check verifies decisions without running a model.

## DeepSeek Harness

| Check | What a pass establishes |
| --- | --- |
| [Offline search](tools/dsh/README.md) | The local Python server exposes one trial tool and returns the expected citation over stdio. |
| [Live profile](tools/dsh/README.md) | The pinned headless client called the trial server and printed the matching ID and full digest. |

The optional launcher targets CLI and MCP client `0.1.2-alpha.4`. It changes
the unscoped registry key in memory for that process. This is a separate
checkout tool outside the eight reference adapters. See the
[observed trials and misses](docs/BENCHMARKS.md) before relying on model choice.

## Removal

Unlink selected documents and unregister only the hooks or services you enabled. Keep user data outside the package. Check for other consumers before retiring a shared dependency. For a managed installation, use [upgrade and removal](docs/UPDATE-AND-REMOVE.md).

## Adaptive Communication

The [communication profile](modules/adaptive-communication/README.md) defaults to Auto. All eight kit SDK adapters return a reply hint on the first accepted user message. The host must use the hint for that reply. DSH and other clients can use standard input with a per-turn context slot. The kit does not register native hooks or enable a network judge. Saved choices including Off take priority.
