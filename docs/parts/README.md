# Choose your upgrades

Start with one problem. Open the card for the smallest part that solves it. The numbers suggest a reading order. The shared integration layer works across these categories.

[Get started](../../GETTING-STARTED.md) · [Compatibility](../../COMPATIBILITY.md) · [Machine-readable inventory](parts.json) · [Attribution](../../ATTRIBUTION.md)

[Set modes for one part, a profile or a harness](../PACK-CONTROLS.md). Connected optional integrations start in Auto.

## How to choose

Each guide starts with a problem and a small example. Try the example before deciding whether to install anything. If a name is unfamiliar, see [the glossary](../ARCHITECTURE.md#terms-you-will-see).

| Your first question | Follow this path |
|---|---|
| Can I use these ideas in an ordinary chat? | Try [Constitution](constitution/README.md), [Master Index](master-index/README.md) or [ICM](icm/README.md) with sample text. |
| Which parts handle memory? | [MemoryWeaver](memoryweaver/README.md) stores records. [Memory Digest](memory-digest/README.md) brings recent pointers into a session. [MARM](marm/README.md) demonstrates how to find evidence. |
| Who does the work and who checks it? | Compare [T0–T4](execution-router/README.md) with [S0–S4](review/README.md). Try the [two-job walkthrough](../ARCHITECTURE.md). |
| Can I change how the agent writes? | Choose the [communication bundle](adaptive-communication/README.md) or just [Caveman](caveman/README.md), [Humanizer](humanizer/README.md) or [technical writing](writing-standard/README.md). |

**How to read delivery labels**

- **Pack, index template, pilot example, paper exercise, templates or contract only** — 24 selections can be exported. Read the description to see whether the files contain executable tools, instructions or an example.
- **Full kit or included in core** — keep shared libraries together. A host is the application that supplies events, permissions and live services.
- **External host, external service or design only** — the guide describes the requirements. Obtain or build the runtime separately.

## 01 · Foundation

| Part | Upgrade | Delivery |
|---|---|---|
| [Constitution](constitution/README.md) | Resolve conflicting instructions and decide what counts as evidence. | Pack |
| [Methodology Charter](methodology/README.md) | Set a repeatable process for planning, checking work and reporting gaps. | Pack |
| [Master Index](master-index/README.md) | Find the right skill or reference by name and task. Keep a single canonical path per entry. | Index template |

## 02 · Context management

| Part | Upgrade | Delivery |
|---|---|---|
| [ICM Workspace](icm/README.md) | Organize a project into stages so an agent opens only the context needed for the current step. | Pilot example |
| [Retrieval Playbook](retrieval-playbook/README.md) | Decide when to look in a skill index, memory, a document or a relationship graph. | Pack |

## 03 · Memory and knowledge

| Part | Upgrade | Delivery |
|---|---|---|
| [MemoryWeaver](memoryweaver/README.md) | Carry decisions and their sources across sessions in a local store. | Pack |
| [Memory Digest](memory-digest/README.md) | Give a new session a short summary of recent memory. | Pack |
| [RAG Orchestrator](rag-orchestrator/README.md) | Ask several knowledge sources through one retrieval interface. | External service |
| [MARM Retrieval](marm/README.md) | Choose exact, semantic, document, relationship or multi-hop retrieval. Preserve source ranking and explain where results came from. | Paper exercise |
| [Ontology Sidecar](ontology/README.md) | Trace links between people, projects, decisions and documents without creating a second authority for facts. | Design only |

## 04 · Cognitive enhancement

| Part | Upgrade | Delivery |
|---|---|---|
| [Reasoning Effort](reasoning-effort/README.md) | Match the amount of analysis to uncertainty and risk. | Pack |
| [Reasoning Shapes](reasoning-shapes/README.md) | Choose one of four reasoning methods for comparing alternatives or checking an answer. | Pack |
| [Recipe Miner](recipe-miner/README.md) | Turn recurring successful work into draft skills for review. | Pack |
| [Practice Loop](practice-loop/README.md) | Convert useful material into a practice task for a person to accept or skip. | Pack |
| [Writing Standard](writing-standard/README.md) | Apply consistent technical writing rules and optionally check them with a linter. | Pack |

## 05 · Safety and governance

| Part | Upgrade | Delivery |
|---|---|---|
| [Command Guards](guards/README.md) | Check potentially destructive commands before they run. | Pack |
| [Review Evaluator · S0–S4](review/README.md) | Set review depth independently from the execution tier. | Included in core |
| [Goals and Goalposts](goalposts/README.md) | Give long jobs a finite endpoint, evidence checks and a stopping rule. | Included in core |

## 06 · Agent orchestration

| Part | Upgrade | Delivery |
|---|---|---|
| [Orchestration Core](orchestration-core/README.md) | Apply one set of authority, capability and execution rules across connected clients. | Full kit |
| [Execution Router · T0–T4](execution-router/README.md) | Choose direct tools, a native agent, a bounded worker, coordinated workers or authorized autonomy. | Included in core |
| [Prime + OMP](prime-omp/README.md) | Coordinate a coding proposal while the host controls final changes. | Contract only |

## 07 · Performance and scaling

| Part | Upgrade | Delivery |
|---|---|---|
| [Token and Compute Controls](token-compute/README.md) | Set request budgets, reuse context and track resource use across adapters. | Full kit |
| [Adaptive Parallelism](parallel/README.md) | Split independent work into bounded jobs and return results to one parent. | Full kit |
| [Orca Workers](orca/README.md) | Run eligible independent coding tasks using a qualified execution provider. | Full kit + host |
| [Herdr Review Host](herdr/README.md) | Host isolated reviewers while the parent evaluator retains the verdict. | External host |
| [Worker Identity and Reconnect](worker-transport/README.md) | Reconnect to a job without confusing worktrees or recording duplicate events. | Pack |

## 08 · Infrastructure and automation

| Part | Upgrade | Delivery |
|---|---|---|
| [Messaging Bridge](messaging/README.md) | Connect a chat platform to an existing agent endpoint. | Pack |
| [n8n Workflows](n8n/README.md) | Attach workflow automation to a selected agent or service. | Templates |
| [Machine Roles](topology/README.md) | Choose which machine owns data, which runs jobs and which serves as a gateway. | Pack |
| [Verified Maintenance](maintenance/README.md) | Gate periodic improvement work on a successful backup and human review. | Pack |

## 09 · Adaptive communication

| Part | Upgrade | Delivery |
|---|---|---|
| [Adaptive Communication Layer](adaptive-communication/README.md) | Select a reply style per turn and share preferences across hosts. | Pack |
| [Reply Register Router](reply-register/README.md) | Select a concise answer, explanation, procedure, document or editing style. | Pack |
| [Caveman](caveman/README.md) | Shorten replies with Lite, Full or Ultra while preserving warnings. | Pack |
| [Humanizer](humanizer/README.md) | Edit prose for natural voice without changing facts or certainty. | Pack |

## Shared · Harness interoperability

| Part | Upgrade | Delivery |
|---|---|---|
| [Installer and Rollback](installer/README.md) | Preview an installation, verify managed files and recover an earlier version. | Full kit |
| [Orchestration Protocol](protocol/README.md) | Give clients and the core one versioned format for requests and results. | Full kit |
| [Adapter SDK](adapter-sdk/README.md) | Connect a new harness by translating events and declaring capabilities. | Full kit |
| [Harness Adapters](adapters/README.md) | Connect one supported client to shared services using its own event format. | Full kit + host |
| [Adapter Conformance Tests](conformance/README.md) | Check that a client follows the shared protocol without contacting a model provider. | Full kit |
