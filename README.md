# StarLotus

StarLotus gives AI assistants tools and instructions for remembering decisions, coordinating work, checking edits and communicating clearly. Choose the upgrades you need for one assistant or share them across several coding clients.

[**52 parts**](#choose-your-upgrades) · [37 selectable packs](#start-with-one-part) · [9 installation profiles](GETTING-STARTED.md) · [Install with your agent](#install-with-your-agent) · [How the parts work together](docs/ARCHITECTURE.md)

<a href="assets/starlotus-map.png">
  <picture>
    <source media="(max-width: 740px)" srcset="assets/starlotus-map-mobile.png">
    <img src="assets/starlotus-map.png" alt="Eight clients can connect to a shared core. It selects who can work and how to review the result. The client runs permitted work and reports evidence or gaps." width="100%">
  </picture>
</a>

[Open the full diagram](assets/starlotus-map.png) · [Walk through a task](docs/ARCHITECTURE.md#when-is-the-task-done) · [Browse the upgrades](#choose-your-upgrades)

> **Open source under GNU GPL version 3.** You may use StarLotus commercially, modify it, and redistribute it under the terms of the license. Read the [license](LICENSE), [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md).

<a name="how-many-layers-should-a-local-model-start-with"></a>

## Choose a level for your local LLM

**Download StarLotus once. Pick one level.** Find your model size in billions of parameters (B), then open the matching instructions. Each level includes the earlier packs. A 7B coding assistant can start directly at **Level 2** with five packs.

| Model size | Setup instructions | Total packs | What you gain |
|---|---|---:|---|
| Up to 3B | [Level 1 · Focus](docs/LOCAL-MODELS.md#size-3b) | 3 | Keep one task in focus |
| Over 3B to 8B | [Level 2 · Checks](docs/LOCAL-MODELS.md#size-8b) | 5 | Check a small edit |
| Over 8B to 14B | [Level 3 · Retrieval](docs/LOCAL-MODELS.md#size-14b) | 7 | Find the right source |
| Over 14B to 32B | [Level 4 · Review](docs/LOCAL-MODELS.md#size-32b) | 9 | Review edits before writing |
| Over 32B | [Level 5 · Reasoning](docs/LOCAL-MODELS.md#size-large) | 11 | Compare competing options |

[**Compare all five levels and get the installer commands**](docs/LOCAL-MODELS.md) · These are suggested starting points. Choose a lower level if your client has limited tools or context.

<a name="upgrade-catalog"></a>

## Choose your upgrades

A harness is the software around a model that supplies instructions, context and tools. Select a name or **Understand** to learn what a part is and how it upgrades your harness before trying the example. **Install** shows what is available. **Configure** explains the choices you control.

Start with one problem. Open the card for the smallest part that solves it. The numbers suggest a reading order. The shared integration layer works across these categories.

[01 Foundation](#foundation) · [02 Context](#context-management) · [03 Memory](#memory-and-knowledge) · [04 Reasoning](#cognitive-enhancement) · [05 Safety](#safety-and-governance)<br>
[06 Orchestration](#agent-orchestration) · [07 Performance](#performance-and-scaling) · [08 Automation](#infrastructure-and-automation) · [09 Communication](#adaptive-communication) · [Shared Interoperability](#harness-interoperability)

### How to choose

The guides cover different decisions. Follow [a draft through an n8n workflow](docs/parts/n8n/README.md#understand), [trace a missing source in MARM](docs/parts/marm/README.md#understand) or [compare three versions of one status update](docs/parts/caveman/README.md#understand). If a name is unfamiliar, see [the glossary](docs/ARCHITECTURE.md#terms-you-will-see).

| Your first question | Follow this path |
|---|---|
| Can I use these ideas in an ordinary chat? | Try [Constitution](docs/parts/constitution/README.md), [Master Index](docs/parts/master-index/README.md) or [ICM](docs/parts/icm/README.md) with sample text. |
| Which parts handle memory? | [MemoryWeaver](docs/parts/memoryweaver/README.md) stores records. [Memory Digest](docs/parts/memory-digest/README.md) brings recent pointers into a session. [Session Continuity](docs/parts/session-continuity/README.md) carries one unfinished task to another assistant. [MARM](docs/parts/marm/README.md) searches local records and follows cited links. |
| Who does the work and who checks it? | Compare [T0–T4](docs/parts/execution-router/README.md) with [S0–S4](docs/parts/review/README.md). Try the [two-job walkthrough](docs/ARCHITECTURE.md). |
| Can I change how the agent writes? | Choose the [communication bundle](docs/parts/adaptive-communication/README.md) or just [Caveman](docs/parts/caveman/README.md), [Humanizer](docs/parts/humanizer/README.md) or [technical writing](docs/parts/writing-standard/README.md). |

**How to read delivery labels**

- **Pack, index template, pilot example, templates or contract only** — 37 selections can be exported. Read the description to see whether the files contain executable tools, instructions or an example.
- **Full kit or included in core** — keep shared libraries together. A host is the application that supplies events, permissions and live services.
- **External host, external service or design only** — the guide describes the requirements. Obtain or build the runtime separately.

<a name="foundation"></a>

### 01 · Foundation

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Constitution](docs/parts/constitution/README.md) | Resolve conflicting instructions and decide what counts as evidence. | Pack | [Understand](docs/parts/constitution/README.md#understand) · [Install](docs/parts/constitution/README.md#install) · [Configure](docs/parts/constitution/README.md#configure) |
| [Methodology Charter](docs/parts/methodology/README.md) | Set a repeatable process for planning, checking work and reporting gaps. | Pack | [Understand](docs/parts/methodology/README.md#understand) · [Install](docs/parts/methodology/README.md#install) · [Configure](docs/parts/methodology/README.md#configure) |
| [Master Index](docs/parts/master-index/README.md) | Find the right skill or reference by name and task. Keep a single canonical path per entry. | Index template | [Understand](docs/parts/master-index/README.md#understand) · [Install](docs/parts/master-index/README.md#install) · [Configure](docs/parts/master-index/README.md#configure) |

<a name="context-management"></a>

### 02 · Context management

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [ICM Workspace](docs/parts/icm/README.md) | Organize a project into stages so an agent opens only the context needed for the current step. | Pilot example | [Understand](docs/parts/icm/README.md#understand) · [Install](docs/parts/icm/README.md#install) · [Configure](docs/parts/icm/README.md#configure) |
| [Retrieval Playbook](docs/parts/retrieval-playbook/README.md) | Decide when to look in a skill index, memory, a document or a relationship graph. | Pack | [Understand](docs/parts/retrieval-playbook/README.md#understand) · [Install](docs/parts/retrieval-playbook/README.md#install) · [Configure](docs/parts/retrieval-playbook/README.md#configure) |

<a name="memory-and-knowledge"></a>

### 03 · Memory and knowledge

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [MemoryWeaver](docs/parts/memoryweaver/README.md) | Carry decisions and their sources across sessions in a local store. | Pack | [Understand](docs/parts/memoryweaver/README.md#understand) · [Install](docs/parts/memoryweaver/README.md#install) · [Configure](docs/parts/memoryweaver/README.md#configure) |
| [Memory Digest](docs/parts/memory-digest/README.md) | Give a new session a short summary of recent memory. | Pack | [Understand](docs/parts/memory-digest/README.md#understand) · [Install](docs/parts/memory-digest/README.md#install) · [Configure](docs/parts/memory-digest/README.md#configure) |
| [Session Continuity](docs/parts/session-continuity/README.md) | Resume one approved task in another assistant with the evidence and open questions intact. | Pack | [Understand](docs/parts/session-continuity/README.md#understand) · [Install](docs/parts/session-continuity/README.md#install) · [Configure](docs/parts/session-continuity/README.md#configure) |
| [RAG Orchestrator](docs/parts/rag-orchestrator/README.md) | Ask several knowledge sources through one retrieval interface. | External service | [Understand](docs/parts/rag-orchestrator/README.md#understand) · [Install](docs/parts/rag-orchestrator/README.md#install) · [Configure](docs/parts/rag-orchestrator/README.md#configure) |
| [MARM Retrieval](docs/parts/marm/README.md) | Search scoped records, find documents and follow up to three explicit links with a citation for each step. | Pack | [Understand](docs/parts/marm/README.md#understand) · [Install](docs/parts/marm/README.md#install) · [Configure](docs/parts/marm/README.md#configure) |
| [Knowledge Graph](docs/parts/knowledge-graph/README.md) | Join a document to linked records, cite each step and show where the evidence ends. | Pack | [Understand](docs/parts/knowledge-graph/README.md#understand) · [Install](docs/parts/knowledge-graph/README.md#install) · [Configure](docs/parts/knowledge-graph/README.md#configure) |
| [Ontology Sidecar](docs/parts/ontology/README.md) | Trace links between people, projects, decisions and documents without creating a second authority for facts. | Design only | [Understand](docs/parts/ontology/README.md#understand) · [Install](docs/parts/ontology/README.md#install) · [Configure](docs/parts/ontology/README.md#configure) |

<a name="cognitive-enhancement"></a>

### 04 · Cognitive enhancement

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Reasoning Effort](docs/parts/reasoning-effort/README.md) | Match the amount of analysis to uncertainty and risk. | Pack | [Understand](docs/parts/reasoning-effort/README.md#understand) · [Install](docs/parts/reasoning-effort/README.md#install) · [Configure](docs/parts/reasoning-effort/README.md#configure) |
| [Reasoning Shapes](docs/parts/reasoning-shapes/README.md) | Choose one of four reasoning methods for comparing alternatives or checking an answer. | Pack | [Understand](docs/parts/reasoning-shapes/README.md#understand) · [Install](docs/parts/reasoning-shapes/README.md#install) · [Configure](docs/parts/reasoning-shapes/README.md#configure) |
| [Recipe Miner](docs/parts/recipe-miner/README.md) | Turn recurring successful work into draft skills for review. | Pack | [Understand](docs/parts/recipe-miner/README.md#understand) · [Install](docs/parts/recipe-miner/README.md#install) · [Configure](docs/parts/recipe-miner/README.md#configure) |
| [Practice Loop](docs/parts/practice-loop/README.md) | Convert useful material into a practice task for a person to accept or skip. | Pack | [Understand](docs/parts/practice-loop/README.md#understand) · [Install](docs/parts/practice-loop/README.md#install) · [Configure](docs/parts/practice-loop/README.md#configure) |
| [Writing Standard](docs/parts/writing-standard/README.md) | Apply consistent technical writing rules and optionally check them with a linter. | Pack | [Understand](docs/parts/writing-standard/README.md#understand) · [Install](docs/parts/writing-standard/README.md#install) · [Configure](docs/parts/writing-standard/README.md#configure) |

<a name="safety-and-governance"></a>

### 05 · Safety and governance

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Command Guards](docs/parts/guards/README.md) | Check potentially destructive commands before they run. | Pack | [Understand](docs/parts/guards/README.md#understand) · [Install](docs/parts/guards/README.md#install) · [Configure](docs/parts/guards/README.md#configure) |
| [Review Evaluator · S0–S4](docs/parts/review/README.md) | Set review depth independently from the execution tier. | Included in core | [Understand](docs/parts/review/README.md#understand) · [Install](docs/parts/review/README.md#install) · [Configure](docs/parts/review/README.md#configure) |
| [Goals and Goalposts](docs/parts/goalposts/README.md) | Give long jobs a finite endpoint, evidence checks and a stopping rule. | Included in core | [Understand](docs/parts/goalposts/README.md#understand) · [Install](docs/parts/goalposts/README.md#install) · [Configure](docs/parts/goalposts/README.md#configure) |

[Back to Choose your upgrades](#choose-your-upgrades) · [Install with your agent](#install-with-your-agent)

<a name="agent-orchestration"></a>

### 06 · Agent orchestration

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Orchestration Core](docs/parts/orchestration-core/README.md) | Apply one set of authority, capability and execution rules across connected clients. | Full kit | [Understand](docs/parts/orchestration-core/README.md#understand) · [Install](docs/parts/orchestration-core/README.md#install) · [Configure](docs/parts/orchestration-core/README.md#configure) |
| [Execution Router · T0–T4](docs/parts/execution-router/README.md) | Choose direct tools, a native agent, a bounded worker, coordinated workers or authorized autonomy. | Included in core | [Understand](docs/parts/execution-router/README.md#understand) · [Install](docs/parts/execution-router/README.md#install) · [Configure](docs/parts/execution-router/README.md#configure) |
| [Prime + OMP](docs/parts/prime-omp/README.md) | Coordinate a coding proposal while the host controls final changes. | Contract only | [Understand](docs/parts/prime-omp/README.md#understand) · [Install](docs/parts/prime-omp/README.md#install) · [Configure](docs/parts/prime-omp/README.md#configure) |
| [Execution Providers](docs/parts/execution-providers/README.md) | Test a provider before handing it work and avoid duplicate jobs when a launch reply goes missing. | Pack | [Understand](docs/parts/execution-providers/README.md#understand) · [Install](docs/parts/execution-providers/README.md#install) · [Configure](docs/parts/execution-providers/README.md#configure) |
| [Profile Manager](docs/parts/profile-manager/README.md) | Switch working roles with separate session notes and tool rules, then restore the previous role. | Pack | [Understand](docs/parts/profile-manager/README.md#understand) · [Install](docs/parts/profile-manager/README.md#install) · [Configure](docs/parts/profile-manager/README.md#configure) |

<a name="performance-tools"></a>
<a name="performance-and-scaling"></a>

### 07 · Performance and scaling

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Execution Efficiency](docs/parts/execution-efficiency/README.md) | Fit high-priority context and a reply into a known budget. | Pack | [Understand](docs/parts/execution-efficiency/README.md#understand) · [Install](docs/parts/execution-efficiency/README.md#install) · [Configure](docs/parts/execution-efficiency/README.md#configure) |
| [Verified Execution](docs/parts/verified-execution/README.md) | Check a draft against independent text requirements before a write. | Pack | [Understand](docs/parts/verified-execution/README.md#understand) · [Install](docs/parts/verified-execution/README.md#install) · [Configure](docs/parts/verified-execution/README.md#configure) |
| [Performance Runtime](docs/parts/performance-runtime/README.md) | Reuse a checker across drafts and stop it when inputs change or a check stalls. | Pack | [Understand](docs/parts/performance-runtime/README.md#understand) · [Install](docs/parts/performance-runtime/README.md#install) · [Configure](docs/parts/performance-runtime/README.md#configure) |
| [Execution Inspector](docs/parts/execution-inspector/README.md) | Compare two runs in a local timeline to find slow steps, retries and token use. | Pack | [Understand](docs/parts/execution-inspector/README.md#understand) · [Install](docs/parts/execution-inspector/README.md#install) · [Configure](docs/parts/execution-inspector/README.md#configure) |
| [Change Preview](docs/parts/change-preview/README.md) | Show exactly what one proposed edit would replace and detect stale inputs. | Pack | [Understand](docs/parts/change-preview/README.md#understand) · [Install](docs/parts/change-preview/README.md#install) · [Configure](docs/parts/change-preview/README.md#configure) |
| [Project Review](docs/parts/project-review/README.md) | Require a human decision and preserve a verified backup for a text change. | Pack | [Understand](docs/parts/project-review/README.md#understand) · [Install](docs/parts/project-review/README.md#install) · [Configure](docs/parts/project-review/README.md#configure) |
| [Token and Compute Controls](docs/parts/token-compute/README.md) | Set request budgets, reuse context and track resource use across adapters. | Full kit | [Understand](docs/parts/token-compute/README.md#understand) · [Install](docs/parts/token-compute/README.md#install) · [Configure](docs/parts/token-compute/README.md#configure) |
| [Adaptive Parallelism](docs/parts/parallel/README.md) | Split independent work into bounded jobs and return results to one parent. | Full kit | [Understand](docs/parts/parallel/README.md#understand) · [Install](docs/parts/parallel/README.md#install) · [Configure](docs/parts/parallel/README.md#configure) |
| [Orca Workers](docs/parts/orca/README.md) | Run eligible independent coding tasks using a qualified execution provider. | Full kit + host | [Understand](docs/parts/orca/README.md#understand) · [Install](docs/parts/orca/README.md#install) · [Configure](docs/parts/orca/README.md#configure) |
| [Herdr Review Host](docs/parts/herdr/README.md) | Host isolated reviewers while the parent evaluator retains the verdict. | External host | [Understand](docs/parts/herdr/README.md#understand) · [Install](docs/parts/herdr/README.md#install) · [Configure](docs/parts/herdr/README.md#configure) |
| [Worker Identity and Reconnect](docs/parts/worker-transport/README.md) | Reconnect to a job without confusing worktrees or recording duplicate events. | Pack | [Understand](docs/parts/worker-transport/README.md#understand) · [Install](docs/parts/worker-transport/README.md#install) · [Configure](docs/parts/worker-transport/README.md#configure) |

Choose the `performance` profile for Execution Efficiency, Verified Execution, Change Preview and Project Review. You can also install each separately. Project Review requires human confirmation to apply or undo a change.

<a name="infrastructure-and-automation"></a>

### 08 · Infrastructure and automation

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Messaging Bridge](docs/parts/messaging/README.md) | Connect a chat platform to an existing agent endpoint. | Pack | [Understand](docs/parts/messaging/README.md#understand) · [Install](docs/parts/messaging/README.md#install) · [Configure](docs/parts/messaging/README.md#configure) |
| [n8n Workflows](docs/parts/n8n/README.md) | Check access to your n8n server and see how to schedule a draft for review. | Templates | [Understand](docs/parts/n8n/README.md#understand) · [Install](docs/parts/n8n/README.md#install) · [Configure](docs/parts/n8n/README.md#configure) |
| [Machine Roles](docs/parts/topology/README.md) | Choose which machine owns data, which runs jobs and which serves as a gateway. | Pack | [Understand](docs/parts/topology/README.md#understand) · [Install](docs/parts/topology/README.md#install) · [Configure](docs/parts/topology/README.md#configure) |
| [Live Operations](docs/parts/live-operations/README.md) | Detect an outage, retry the connection and report when the service responds again. | Pack | [Understand](docs/parts/live-operations/README.md#understand) · [Install](docs/parts/live-operations/README.md#install) · [Configure](docs/parts/live-operations/README.md#configure) |
| [Project Extensions](docs/parts/project-extensions/README.md) | Catch missing comic pages, unresolved Ren’Py jumps and JSON errors in one selected project. | Pack | [Understand](docs/parts/project-extensions/README.md#understand) · [Install](docs/parts/project-extensions/README.md#install) · [Configure](docs/parts/project-extensions/README.md#configure) |
| [Verified Maintenance](docs/parts/maintenance/README.md) | Gate periodic improvement work on a successful backup and human review. | Pack | [Understand](docs/parts/maintenance/README.md#understand) · [Install](docs/parts/maintenance/README.md#install) · [Configure](docs/parts/maintenance/README.md#configure) |

<a name="adaptive-communication"></a>

### 09 · Adaptive communication

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Adaptive Communication Layer](docs/parts/adaptive-communication/README.md) | Select a reply style per turn and share preferences across hosts. | Pack | [Understand](docs/parts/adaptive-communication/README.md#understand) · [Install](docs/parts/adaptive-communication/README.md#install) · [Configure](docs/parts/adaptive-communication/README.md#configure) |
| [Learning Hooks](docs/parts/learning-hooks/README.md) | Practice with a short lesson after eligible chat replies while keeping code and data unchanged. | Pack | [Understand](docs/parts/learning-hooks/README.md#understand) · [Install](docs/parts/learning-hooks/README.md#install) · [Configure](docs/parts/learning-hooks/README.md#configure) |
| [Reply Register Router](docs/parts/reply-register/README.md) | Select a concise answer, explanation, procedure, document or editing style. | Pack | [Understand](docs/parts/reply-register/README.md#understand) · [Install](docs/parts/reply-register/README.md#install) · [Configure](docs/parts/reply-register/README.md#configure) |
| [Caveman](docs/parts/caveman/README.md) | Shorten replies with Lite, Full or Ultra while preserving warnings. | Pack | [Understand](docs/parts/caveman/README.md#understand) · [Install](docs/parts/caveman/README.md#install) · [Configure](docs/parts/caveman/README.md#configure) |
| [Humanizer](docs/parts/humanizer/README.md) | Edit prose for natural voice without changing facts or certainty. | Pack | [Understand](docs/parts/humanizer/README.md#understand) · [Install](docs/parts/humanizer/README.md#install) · [Configure](docs/parts/humanizer/README.md#configure) |

<a name="harness-interoperability"></a>

### Shared · Harness interoperability

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Installer and Rollback](docs/parts/installer/README.md) | Preview an installation, verify managed files and recover an earlier version. | Full kit | [Understand](docs/parts/installer/README.md#understand) · [Install](docs/parts/installer/README.md#install) · [Configure](docs/parts/installer/README.md#configure) |
| [Orchestration Protocol](docs/parts/protocol/README.md) | Give clients and the core one versioned format for requests and results. | Full kit | [Understand](docs/parts/protocol/README.md#understand) · [Install](docs/parts/protocol/README.md#install) · [Configure](docs/parts/protocol/README.md#configure) |
| [Adapter SDK](docs/parts/adapter-sdk/README.md) | Connect a new harness by translating events and declaring capabilities. | Full kit | [Understand](docs/parts/adapter-sdk/README.md#understand) · [Install](docs/parts/adapter-sdk/README.md#install) · [Configure](docs/parts/adapter-sdk/README.md#configure) |
| [Harness Adapters](docs/parts/adapters/README.md) | Connect one supported client to shared services using its own event format. | Full kit + host | [Understand](docs/parts/adapters/README.md#understand) · [Install](docs/parts/adapters/README.md#install) · [Configure](docs/parts/adapters/README.md#configure) |
| [Adapter Conformance Tests](docs/parts/conformance/README.md) | Check that a client follows the shared protocol without contacting a model provider. | Full kit | [Understand](docs/parts/conformance/README.md#understand) · [Install](docs/parts/conformance/README.md#install) · [Configure](docs/parts/conformance/README.md#configure) |

[Back to Choose your upgrades](#choose-your-upgrades) · [Install with your agent](#install-with-your-agent)

[Get started](GETTING-STARTED.md) · [Compatibility](COMPATIBILITY.md) · [Machine-readable inventory](docs/parts/parts.json) · [Attribution](ATTRIBUTION.md)

[Set modes for one part, a profile or a harness](docs/PACK-CONTROLS.md). Connected optional integrations start in Auto.

[Connect the tools](docs/CONNECTED.md) to search selected documents, validate drafts, review a queue or check a project installation.

## See one change without installing anything

A release note says “The import tool accepts CSV and PDF.” Only CSV has been verified. Ask an assistant to review that sentence without editing it.

1. Open the [sample workspace](docs/parts/examples/icm-demo/START.md) and follow the review link.
2. If your chat cannot read files, paste the review instructions and draft into it. Compare the draft against the single verified fact. Which part needs evidence?
3. A useful response flags PDF as unverified, suggests “The import tool accepts CSV” and leaves the file alone.

[ICM](docs/parts/icm/README.md) limits what the reviewer reads. The [Constitution](docs/parts/constitution/README.md) explains why a suggestion stays separate from permission to edit. [Follow the same project through a coding change](docs/ARCHITECTURE.md) to see when workers and reviewers become useful.

## Install with your agent

Paste the GitHub repository link alongside this request.

> Install StarLotus from the linked repository for my current project. Follow docs/UNIVERSAL-INSTALL.md, preview all compatible packs, preserve my settings, apply the approved changes and verify the result.

**Want less?** Replace "all compatible packs" with "only the reasoning profile" or "only constitution and icm". [Universal installer and controls](docs/UNIVERSAL-INSTALL.md) | [Browse 52 parts](docs/parts/README.md)

From a separate trusted checkout with Python 3.11+, preview your choice. Substitute your actual project path.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --all

Review the output, then repeat with `--apply --yes`. Reopen the project to load its instructions. Hooks, accounts and services still need their own setup.

**First StarLotus installation?** Choose new program and data directories. StarLotus uses its own package names, settings and connection records. See [the setup guide](GETTING-STARTED.md#installing-alongside-an-earlier-kit) before bringing over an existing project.

**Packs start in Auto when connected.** [Control each pack](docs/PACK-CONTROLS.md) across hosts or for one harness. Choose **Auto**, **On**, **Watch** or **Off**. For a standalone ZIP, attach the included `STARLOTUS.md` as project instructions. Services and enforcement hooks need their own connections.

## Start with one part

Read the [Constitution example](docs/parts/examples/constitution.md) in any chat client. No setup is required for that exercise.

For a portable file pack, open the extracted kit folder in a terminal. Use Python 3.11 or newer. [Step-by-step instructions](GETTING-STARTED.md) include the nine profiles, Windows setup and individual selections.

[PowerShell] Preview the four introductory examples. The second command creates a new archive in the parent folder.

```powershell
python -B installer/parts.py --profile explore
python -B installer/parts.py --profile explore --output ../explore.zip --apply --yes
```

Open `starlotus-parts/START.md` inside the selection. Review each file before linking it to your agent. The [catalog](docs/parts/README.md) explains **52 capabilities**. You can select **37** as file packs. These include examples, templates and contracts. The selector leaves host settings and services untouched. Core features such as S0–S4 share the full installation. External services need separate setup.

## Connect a client

For the complete managed installation, follow the [full quick start](docs/QUICK-START.md). Start on one PC, keep personal data outside the installation and connect only the clients and services you need. See [upgrade and removal](docs/UPDATE-AND-REMOVE.md).

| Interface | How it fits |
|---|---|
| Written instructions | Any client that reads prompts or project files can try the guides. |
| Hooks and services | The host supplies the relevant event, permissions or endpoint. |
| Harness adapters | Eight [reference adapters](docs/parts/adapters/README.md) translate native events into the [protocol](docs/parts/protocol/README.md). |
| Shared core | The [core](docs/parts/orchestration-core/README.md) selects how to execute work and how to review it. The host verifies live capabilities. |

See [how a request moves through the shared core](docs/ARCHITECTURE.md#how-the-harness-works) and [what each adapter supports](modules/adapters/README.md).

[PowerShell] Check Command Guards with its own 67 tests before connecting it. In its self-test, 67 cases exercise the included policy. Test enforcement separately on your host.

```powershell
python -B modules/guards/test-dry-run-gate.py
```

## What stays separate

- The maintainer snapshot stays in the private source repository. The public distribution and recipient ZIP exclude it. Install your own runtimes and configure access locally.
- The portable [Prime + OMP contract](docs/parts/prime-omp/README.md) requires a separate live bridge. Parallel workers and reviewer processes require host qualification.
- [MARM](docs/parts/marm/README.md) includes a standalone local search tool. Connect your own ranker for semantic search beyond aliases and keywords.
- Review the [release sequence](docs/parts/ROADMAP.md) to see how the next packages fit together.

Maintainers should read [AGENTS.md](AGENTS.md) and the Git-only file `KIT-MAINTENANCE.md` before changing the distribution.
