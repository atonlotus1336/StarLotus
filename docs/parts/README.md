<a name="choose-your-upgrades"></a>

# Module catalogue

[Choose an installation](../UNIVERSAL-INSTALL.md) · [Local task levels](../LOCAL-MODELS.md) · [Configure packs](../PACK-CONTROLS.md) · [Compatibility](../../COMPATIBILITY.md) · [Inventory](parts.json) · [Attribution](../../ATTRIBUTION.md)

The 52 entries include 27 exports with code, 10 guidance or example exports, 12 full-kit components and 3 external or design entries. The 27 include Prime/OMP contract utilities and n8n templates. A script in an export does not imply a working host connection.

Six reference adapters translate requests and responses for Codex, Claude Code, OpenCode, Pi, MOA and Antigravity. Hermes also checks profile surfaces. Cursor ships hook scripts. Native registration, host approval and a successful live call are separate checks.

The orchestration core evaluates policy in memory and can read its catalog, persist session memory and call bound local tools. Worker execution and external review need host callbacks. A provider-free check verifies decisions without running a model.

The **52 parts** are grouped by what they do. Browse the nine categories in any order. The shared interoperability tools connect clients across categories.

[Run a local demonstration](../DEMONSTRATIONS.md) to see what you can verify offline and which parts require a manual review or a separate host.

For a [Custom install](../UNIVERSAL-INSTALL.md#custom), choose the parts you need across any categories. For example, you can combine Constitution, ICM Workspace and Caveman or select just one. The [five task levels](../LOCAL-MODELS.md) guide individual requests and leave installed packs unchanged.

Select a name or **Understand** to learn how a part helps. **Install** explains what ships with it. **Configure** shows which settings you can change.

| What do you need? | Browse |
|---|---|
| Resolve conflicting instructions | [Foundation](#foundation) |
| Load only relevant files | [Context management](#context-management) |
| Find a past decision or its source | [Memory and knowledge](#memory-and-knowledge) |
| Compare options and learn from previous work | [Cognitive enhancement](#cognitive-enhancement) |
| Check permissions and review risky changes | [Safety and governance](#safety-and-governance) |
| Assign work to agents | [Agent orchestration](#agent-orchestration) |
| Check edits and measure performance | [Performance and scaling](#performance-and-scaling) |
| Connect a service or workflow | [Infrastructure and automation](#infrastructure-and-automation) |
| Adjust the length and style of replies | [Adaptive communication](#adaptive-communication) |
| Connect a client across categories | [Shared harness tools](#harness-interoperability) |

## How to choose

| Maturity | What it covers | How to use it |
|---|---|---|
| Supported | Essentials and Advanced starter packs, project preview, verification and rollback | Use the documented local path. Host enforcement and third-party services require separate qualification. |
| Preview | Adaptive task guidance and optional packs beyond those seven, including memory, personal style and worker integrations | Choose explicitly, check compatibility and evaluate on your own project. |
| Research | Benchmark runners, replay data and experimental repair policies | Use a separate checkout for evaluation. No setup runs benchmarks or enables repair experiments. |

These labels describe support scope. Passing a local check cannot establish better coding outcomes. Delivery labels below explain which files ship. A design or an external service entry supplies no local implementation.


The guides cover different decisions. Follow [a draft through an n8n workflow](n8n/README.md#understand), [trace a missing source in MARM](marm/README.md#understand) or [compare three versions of one status update](caveman/README.md#understand). If a name is unfamiliar, see [the glossary](../ARCHITECTURE.md#terms-you-will-see).

| Your first question | Follow this path |
|---|---|
| Can I use these ideas in an ordinary chat? | Try [Constitution](constitution/README.md), [Master Index](master-index/README.md) or [ICM](icm/README.md) with sample text. |
| Which parts handle memory? | [MemoryWeaver](memoryweaver/README.md) stores records. [Memory Digest](memory-digest/README.md) brings recent pointers into a session. [Session Continuity](session-continuity/README.md) carries one unfinished task to another assistant. [MARM](marm/README.md) searches local records and follows cited links. |
| Who does the work and who checks it? | Compare [T0–T4](execution-router/README.md) with [S0–S4](review/README.md). Try the [two-job walkthrough](../ARCHITECTURE.md). |
| Can I change how the agent writes? | Choose the [Adaptive Communication Layer](adaptive-communication/README.md) or [choose one of its components](#adaptive-communication-components). |

**How to read delivery labels**

- **Pack, index template, pilot example, templates or contract only** — 37 selections can be exported. Read the description to see whether the files contain executable tools, instructions or an example.
- **Full kit or included in core** — keep shared libraries together. A host is the application that supplies events, permissions and live services.
- **External host, external service or design only** — the guide describes the requirements. Obtain or build the runtime separately.

<a href="figures/installer.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="figures/installer-mobile.webp">
    <img src="figures/installer.webp" alt="What changes on your computer? Choose the smallest installation that covers your task. Preview first. Detach guidance and remove the managed core separately if needed." width="100%">
  </picture>
</a>

<a name="01--foundation"></a>

## Foundation

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Constitution](constitution/README.md) | Resolve conflicting instructions and decide what counts as evidence. | Pack | [Understand](constitution/README.md#understand) · [Install](constitution/README.md#install) · [Configure](constitution/README.md#configure) |
| [Methodology Charter](methodology/README.md) | Set a repeatable process for planning, checking work and reporting gaps. | Pack | [Understand](methodology/README.md#understand) · [Install](methodology/README.md#install) · [Configure](methodology/README.md#configure) |
| [Master Index](master-index/README.md) | Find the right skill or reference by name and task. Keep a single canonical path per entry. | Index template | [Understand](master-index/README.md#understand) · [Install](master-index/README.md#install) · [Configure](master-index/README.md#configure) |

<a name="02--context-management"></a>

## Context management

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [ICM Workspace](icm/README.md) | Organize a project into stages so an agent opens only the context needed for the current step. | Pilot example | [Understand](icm/README.md#understand) · [Install](icm/README.md#install) · [Configure](icm/README.md#configure) |
| [Retrieval Playbook](retrieval-playbook/README.md) | Decide when to look in a skill index, memory, a document or a relationship graph. | Pack | [Understand](retrieval-playbook/README.md#understand) · [Install](retrieval-playbook/README.md#install) · [Configure](retrieval-playbook/README.md#configure) |

<a name="03--memory-and-knowledge"></a>

## Memory and knowledge

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [MemoryWeaver](memoryweaver/README.md) | Carry decisions and their sources across sessions in a local store. | Pack | [Understand](memoryweaver/README.md#understand) · [Install](memoryweaver/README.md#install) · [Configure](memoryweaver/README.md#configure) |
| [Memory Digest](memory-digest/README.md) | Give a new session a short summary of recent memory. | Pack | [Understand](memory-digest/README.md#understand) · [Install](memory-digest/README.md#install) · [Configure](memory-digest/README.md#configure) |
| [Session Continuity](session-continuity/README.md) | Resume one approved task in another assistant with the evidence and open questions intact. | Pack | [Understand](session-continuity/README.md#understand) · [Install](session-continuity/README.md#install) · [Configure](session-continuity/README.md#configure) |
| [RAG Orchestrator](rag-orchestrator/README.md) | Ask several knowledge sources through one retrieval interface. | External service | [Understand](rag-orchestrator/README.md#understand) · [Install](rag-orchestrator/README.md#install) · [Configure](rag-orchestrator/README.md#configure) |
| [MARM Retrieval](marm/README.md) | Search scoped records, find documents and follow up to three explicit links with a citation for each step. | Pack | [Understand](marm/README.md#understand) · [Install](marm/README.md#install) · [Configure](marm/README.md#configure) |
| [Knowledge Graph](knowledge-graph/README.md) | Join a document to linked records, cite each step and show where the evidence ends. | Pack | [Understand](knowledge-graph/README.md#understand) · [Install](knowledge-graph/README.md#install) · [Configure](knowledge-graph/README.md#configure) |
| [Ontology Sidecar](ontology/README.md) | Trace links between people, projects, decisions and documents without creating a second authority for facts. | Design only | [Understand](ontology/README.md#understand) · [Install](ontology/README.md#install) · [Configure](ontology/README.md#configure) |

<a name="04--cognitive-enhancement"></a>

## Cognitive enhancement

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Reasoning Effort](reasoning-effort/README.md) | Match the amount of analysis to uncertainty and risk. | Pack | [Understand](reasoning-effort/README.md#understand) · [Install](reasoning-effort/README.md#install) · [Configure](reasoning-effort/README.md#configure) |
| [Reasoning Shapes](reasoning-shapes/README.md) | Choose one of four reasoning methods for comparing alternatives or checking an answer. | Pack | [Understand](reasoning-shapes/README.md#understand) · [Install](reasoning-shapes/README.md#install) · [Configure](reasoning-shapes/README.md#configure) |
| [Recipe Miner](recipe-miner/README.md) | Turn recurring successful work into draft skills for review. | Pack | [Understand](recipe-miner/README.md#understand) · [Install](recipe-miner/README.md#install) · [Configure](recipe-miner/README.md#configure) |
| [Practice Loop](practice-loop/README.md) | Convert useful material into a practice task for a person to accept or skip. | Pack | [Understand](practice-loop/README.md#understand) · [Install](practice-loop/README.md#install) · [Configure](practice-loop/README.md#configure) |

For technical prose and procedures, see [Writing Standard](#adaptive-communication-components) under Adaptive Communication Layer.

<a name="05--safety-and-governance"></a>

## Safety and governance

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Command Guards](guards/README.md) | Check potentially destructive commands before they run. | Pack | [Understand](guards/README.md#understand) · [Install](guards/README.md#install) · [Configure](guards/README.md#configure) |
| [Review Evaluator · S0–S4](review/README.md) | Set review depth independently from the execution tier. | Included in core | [Understand](review/README.md#understand) · [Install](review/README.md#install) · [Configure](review/README.md#configure) |
| [Goals and Goalposts](goalposts/README.md) | Give long jobs a finite endpoint, evidence checks and a stopping rule. | Included in core | [Understand](goalposts/README.md#understand) · [Install](goalposts/README.md#install) · [Configure](goalposts/README.md#configure) |

<a name="06--agent-orchestration"></a>

## Agent orchestration

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Orchestration Core](orchestration-core/README.md) | Apply one set of authority, capability and execution rules across connected clients. | Full kit | [Understand](orchestration-core/README.md#understand) · [Install](orchestration-core/README.md#install) · [Configure](orchestration-core/README.md#configure) |
| [Execution Router · T0–T4](execution-router/README.md) | Choose direct tools, a native agent, a bounded worker, coordinated workers or authorized autonomy. | Included in core | [Understand](execution-router/README.md#understand) · [Install](execution-router/README.md#install) · [Configure](execution-router/README.md#configure) |
| [Prime + OMP](prime-omp/README.md) | Coordinate a coding proposal while the host controls final changes. | Contract only | [Understand](prime-omp/README.md#understand) · [Install](prime-omp/README.md#install) · [Configure](prime-omp/README.md#configure) |
| [Execution Providers](execution-providers/README.md) | Test a provider before handing it work and avoid duplicate jobs when a launch reply goes missing. | Pack | [Understand](execution-providers/README.md#understand) · [Install](execution-providers/README.md#install) · [Configure](execution-providers/README.md#configure) |
| [Profile Manager](profile-manager/README.md) | Switch working roles with separate session notes and tool rules, then restore the previous role. | Pack | [Understand](profile-manager/README.md#understand) · [Install](profile-manager/README.md#install) · [Configure](profile-manager/README.md#configure) |

<a name="performance-tools"></a>

<a name="07--performance-and-scaling"></a>

## Performance and scaling

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Execution Efficiency](execution-efficiency/README.md) | Fit high-priority context and a reply into a known budget. | Pack | [Understand](execution-efficiency/README.md#understand) · [Install](execution-efficiency/README.md#install) · [Configure](execution-efficiency/README.md#configure) |
| [Verified Execution](verified-execution/README.md) | Check a draft against independent text requirements before a write. | Pack | [Understand](verified-execution/README.md#understand) · [Install](verified-execution/README.md#install) · [Configure](verified-execution/README.md#configure) |
| [Performance Runtime](performance-runtime/README.md) | Reuse a checker across drafts and stop it when inputs change or a check stalls. | Pack | [Understand](performance-runtime/README.md#understand) · [Install](performance-runtime/README.md#install) · [Configure](performance-runtime/README.md#configure) |
| [Execution Inspector](execution-inspector/README.md) | Compare two runs in a local timeline to find slow steps, retries and token use. | Pack | [Understand](execution-inspector/README.md#understand) · [Install](execution-inspector/README.md#install) · [Configure](execution-inspector/README.md#configure) |
| [Change Preview](change-preview/README.md) | Show exactly what one proposed edit would replace and detect stale inputs. | Pack | [Understand](change-preview/README.md#understand) · [Install](change-preview/README.md#install) · [Configure](change-preview/README.md#configure) |
| [Project Review](project-review/README.md) | Require a human decision and preserve a verified backup for a text change. | Pack | [Understand](project-review/README.md#understand) · [Install](project-review/README.md#install) · [Configure](project-review/README.md#configure) |
| [Token and Compute Controls](token-compute/README.md) | Set request budgets, reuse context and track resource use across adapters. | Full kit | [Understand](token-compute/README.md#understand) · [Install](token-compute/README.md#install) · [Configure](token-compute/README.md#configure) |
| [Adaptive Parallelism](parallel/README.md) | Split independent work into bounded jobs and return results to one parent. | Full kit | [Understand](parallel/README.md#understand) · [Install](parallel/README.md#install) · [Configure](parallel/README.md#configure) |
| [Orca Workers](orca/README.md) | Run eligible independent coding tasks using a qualified execution provider. | Full kit + host | [Understand](orca/README.md#understand) · [Install](orca/README.md#install) · [Configure](orca/README.md#configure) |
| [Herdr Review Host](herdr/README.md) | Host isolated reviewers while the parent evaluator retains the verdict. | External host | [Understand](herdr/README.md#understand) · [Install](herdr/README.md#install) · [Configure](herdr/README.md#configure) |
| [Worker Identity and Reconnect](worker-transport/README.md) | Reconnect to a job without confusing worktrees or recording duplicate events. | Pack | [Understand](worker-transport/README.md#understand) · [Install](worker-transport/README.md#install) · [Configure](worker-transport/README.md#configure) |

<a name="08--infrastructure-and-automation"></a>

## Infrastructure and automation

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Messaging Bridge](messaging/README.md) | Connect a chat platform to an existing agent endpoint. | Pack | [Understand](messaging/README.md#understand) · [Install](messaging/README.md#install) · [Configure](messaging/README.md#configure) |
| [n8n Workflows](n8n/README.md) | Check access to your n8n server and see how to schedule a draft for review. | Templates | [Understand](n8n/README.md#understand) · [Install](n8n/README.md#install) · [Configure](n8n/README.md#configure) |
| [Machine Roles](topology/README.md) | Choose which machine owns data, which runs jobs and which serves as a gateway. | Pack | [Understand](topology/README.md#understand) · [Install](topology/README.md#install) · [Configure](topology/README.md#configure) |
| [Live Operations](live-operations/README.md) | Detect an outage, retry the connection and report when the service responds again. | Pack | [Understand](live-operations/README.md#understand) · [Install](live-operations/README.md#install) · [Configure](live-operations/README.md#configure) |
| [Project Extensions](project-extensions/README.md) | Catch missing comic pages, unresolved Ren’Py jumps and JSON errors in one selected project. | Pack | [Understand](project-extensions/README.md#understand) · [Install](project-extensions/README.md#install) · [Configure](project-extensions/README.md#configure) |
| [Verified Maintenance](maintenance/README.md) | Gate periodic improvement work on a successful backup and human review. | Pack | [Understand](maintenance/README.md#understand) · [Install](maintenance/README.md#install) · [Configure](maintenance/README.md#configure) |

<a name="09--adaptive-communication"></a>

## Adaptive communication

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Adaptive Communication Layer](adaptive-communication/README.md) | Choose a reply style per turn with one router, three writing guides and shared preferences. | Pack | [Understand](adaptive-communication/README.md#understand) · [Install](adaptive-communication/README.md#install) · [Configure](adaptive-communication/README.md#configure) |
| [Learning Hooks](learning-hooks/README.md) | Practice with a short lesson after eligible chat replies while keeping code and data unchanged. | Pack | [Understand](learning-hooks/README.md#understand) · [Install](learning-hooks/README.md#install) · [Configure](learning-hooks/README.md#configure) |

<a name="adaptive-communication-components"></a>

### Adaptive Communication Layer components

The layer includes all four components below. Choose the layer for the complete setup, or use a component's **Install** link to select it individually. The Reply Register Router chooses one style hint per turn. The three writing guides describe how to apply that style.

| Component | What it does | Delivery | Guide |
|---|---|---|---|
| [Reply Register Router](reply-register/README.md) | Select a concise answer, explanation, procedure, document or editing style. | Included · selectable | [Understand](reply-register/README.md#understand) · [Install](reply-register/README.md#install) · [Configure](reply-register/README.md#configure) |
| [Caveman](caveman/README.md) | Shorten replies with Lite, Full or Ultra while preserving warnings. | Included · selectable | [Understand](caveman/README.md#understand) · [Install](caveman/README.md#install) · [Configure](caveman/README.md#configure) |
| [Humanizer](humanizer/README.md) | Edit prose for natural voice without changing facts or certainty. | Included · selectable | [Understand](humanizer/README.md#understand) · [Install](humanizer/README.md#install) · [Configure](humanizer/README.md#configure) |
| [Writing Standard](writing-standard/README.md) | Apply consistent technical writing rules and optionally check them with a linter. | Included · selectable | [Understand](writing-standard/README.md#understand) · [Install](writing-standard/README.md#install) · [Configure](writing-standard/README.md#configure) |

<a name="shared--harness-interoperability"></a>

## Harness interoperability

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Installer and Rollback](installer/README.md) | Preview an installation, verify managed files and recover an earlier version. | Full kit | [Understand](installer/README.md#understand) · [Install](installer/README.md#install) · [Configure](installer/README.md#configure) |
| [Orchestration Protocol](protocol/README.md) | Give clients and the core one versioned format for requests and results. | Full kit | [Understand](protocol/README.md#understand) · [Install](protocol/README.md#install) · [Configure](protocol/README.md#configure) |
| [Adapter SDK](adapter-sdk/README.md) | Connect a new harness by translating events and declaring capabilities. | Full kit | [Understand](adapter-sdk/README.md#understand) · [Install](adapter-sdk/README.md#install) · [Configure](adapter-sdk/README.md#configure) |
| [Harness Adapters](adapters/README.md) | Connect one supported client to shared services using its own event format. | Full kit + host | [Understand](adapters/README.md#understand) · [Install](adapters/README.md#install) · [Configure](adapters/README.md#configure) |
| [Adapter Conformance Tests](conformance/README.md) | Check that a client follows the shared protocol without contacting a model provider. | Full kit | [Understand](conformance/README.md#understand) · [Install](conformance/README.md#install) · [Configure](conformance/README.md#configure) |
