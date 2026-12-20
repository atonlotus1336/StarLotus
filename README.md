# StarLotus

StarLotus is a collection of parts for AI assistants. Use a single guide in a chat, assemble a pack for your project or connect several coding clients to the same rules for work and review.

[All 43 parts](docs/parts/README.md) · [How the parts work together](docs/ARCHITECTURE.md) · [Get started](GETTING-STARTED.md) · [Compatibility](COMPATIBILITY.md) · [Attribution](ATTRIBUTION.md)

> **Open source under GNU GPL version 3.** You may use StarLotus commercially, modify it, and redistribute it under the terms of the license. Read the [license](LICENSE), [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md).

## What do you want to improve?

A harness is the software around an AI model that supplies instructions, context and tools. Choose **Understand** to learn what each part is, what it adds to that software and when it helps. A worked example follows. **Install** shows what you can use, including examples and dependencies. **Configure** explains the choices for that part.

[Browse all 43 guides by category](docs/parts/README.md) · [Install with your agent](#install-with-your-agent) · [Change modes](docs/PACK-CONTROLS.md)

| I want my agent to… | Part | What you get | Guide |
|---|---|---|---|
| Resolve conflicting instructions | [Constitution](docs/parts/constitution/README.md) | A written policy and a test case  | [Understand](docs/parts/constitution/README.md#understand) · [Install](docs/parts/constitution/README.md#install) · [Configure](docs/parts/constitution/README.md#configure) |
| Find the right skill | [Master Index](docs/parts/master-index/README.md) | An editable lookup table  | [Understand](docs/parts/master-index/README.md#understand) · [Install](docs/parts/master-index/README.md#install) · [Configure](docs/parts/master-index/README.md#configure) |
| Focus on one project stage | [ICM Workspace](docs/parts/icm/README.md) | A sample folder-based workflow  | [Understand](docs/parts/icm/README.md#understand) · [Install](docs/parts/icm/README.md#install) · [Configure](docs/parts/icm/README.md#configure) |
| Find evidence for different questions | [MARM Retrieval](docs/parts/marm/README.md) | Search local records and follow cited links | [Understand](docs/parts/marm/README.md#understand) · [Install](docs/parts/marm/README.md#install) · [Configure](docs/parts/marm/README.md#configure) |
| Remember decisions across sessions | [MemoryWeaver](docs/parts/memoryweaver/README.md) | Python software for a local memory store  | [Understand](docs/parts/memoryweaver/README.md#understand) · [Install](docs/parts/memoryweaver/README.md#install) · [Configure](docs/parts/memoryweaver/README.md#configure) |
| Check a command before it runs | [Command Guards](docs/parts/guards/README.md) | A Python gate for compatible clients  | [Understand](docs/parts/guards/README.md#understand) · [Install](docs/parts/guards/README.md#install) · [Configure](docs/parts/guards/README.md#configure) |
| Compare several possible answers | [Reasoning Shapes](docs/parts/reasoning-shapes/README.md) | Four written methods  | [Understand](docs/parts/reasoning-shapes/README.md#understand) · [Install](docs/parts/reasoning-shapes/README.md#install) · [Configure](docs/parts/reasoning-shapes/README.md#configure) |
| Choose the right reply style | [Adaptive Communication](docs/parts/adaptive-communication/README.md) | Reply guidance for a connected client, including [technical writing](docs/parts/writing-standard/README.md)  | [Understand](docs/parts/adaptive-communication/README.md#understand) · [Install](docs/parts/adaptive-communication/README.md#install) · [Configure](docs/parts/adaptive-communication/README.md#configure) |
| Coordinate coding work | [Execution Router · T0–T4](docs/parts/execution-router/README.md) | Choose direct tools, an agent or coordinated work  | [Understand](docs/parts/execution-router/README.md#understand) · [Install](docs/parts/execution-router/README.md#install) · [Configure](docs/parts/execution-router/README.md#configure) |
| Decide how much checking a change needs | [Review Evaluator · S0–S4](docs/parts/review/README.md) | Independent risk and evidence checks in the core  | [Understand](docs/parts/review/README.md#understand) · [Install](docs/parts/review/README.md#install) · [Configure](docs/parts/review/README.md#configure) |
| Know when a long task is finished | [Goals and Goalposts](docs/parts/goalposts/README.md) | An agreed endpoint and a record of remaining work  | [Understand](docs/parts/goalposts/README.md#understand) · [Install](docs/parts/goalposts/README.md#install) · [Configure](docs/parts/goalposts/README.md#configure) |
| Control resource usage | [Token and Compute Controls](docs/parts/token-compute/README.md) | An optional full-kit integration  | [Understand](docs/parts/token-compute/README.md#understand) · [Install](docs/parts/token-compute/README.md#install) · [Configure](docs/parts/token-compute/README.md#configure) |
| Schedule a blog draft | [n8n](docs/parts/n8n/README.md) | A connection template, API checks and an example to build | [Understand](docs/parts/n8n/README.md#understand) · [Install](docs/parts/n8n/README.md#install) · [Configure](docs/parts/n8n/README.md#configure) |
| Fit essential context into a request | [Execution Efficiency](docs/parts/execution-efficiency/README.md) | A planner for measured token counts | [Understand](docs/parts/execution-efficiency/README.md#understand) · [Install](docs/parts/execution-efficiency/README.md#install) · [Configure](docs/parts/execution-efficiency/README.md#configure) |
| Catch a bad draft before writing | [Verified Execution](docs/parts/verified-execution/README.md) | Read-only checks against trusted text rules | [Understand](docs/parts/verified-execution/README.md#understand) · [Install](docs/parts/verified-execution/README.md#install) · [Configure](docs/parts/verified-execution/README.md#configure) |
| See what would change | [Change Preview](docs/parts/change-preview/README.md) | A single-file comparison with a freshness check | [Understand](docs/parts/change-preview/README.md#understand) · [Install](docs/parts/change-preview/README.md#install) · [Configure](docs/parts/change-preview/README.md#configure) |
| Approve or undo an edit | [Project Review](docs/parts/project-review/README.md) | Interactive local review and recovery | [Understand](docs/parts/project-review/README.md#understand) · [Install](docs/parts/project-review/README.md#install) · [Configure](docs/parts/project-review/README.md#configure) |

The catalog identifies which parts are file packs, full-kit features, outside services or examples.

[Browse every part by category](docs/parts/README.md) · [Compare execution and review](docs/ARCHITECTURE.md#read-the-decision-before-trusting-the-outcome)

**Want all four new tools?** Ask for the `performance` profile or [choose one tool](docs/parts/README.md#performance-tools). Each installs its own guidance. A human confirms each write or undo made through Project Review.

<details>
<summary>Browse the other 26 parts</summary>

| Part | What it adds | Guide |
|---|---|---|
| [Methodology Charter](docs/parts/methodology/README.md) | Set a repeatable process for planning, checking work and reporting gaps. | [Understand](docs/parts/methodology/README.md#understand) · [Install](docs/parts/methodology/README.md#install) · [Configure](docs/parts/methodology/README.md#configure) |
| [Retrieval Playbook](docs/parts/retrieval-playbook/README.md) | Decide when to look in a skill index, memory, a document or a relationship graph. | [Understand](docs/parts/retrieval-playbook/README.md#understand) · [Install](docs/parts/retrieval-playbook/README.md#install) · [Configure](docs/parts/retrieval-playbook/README.md#configure) |
| [Memory Digest](docs/parts/memory-digest/README.md) | Give a new session a short summary of recent memory. | [Understand](docs/parts/memory-digest/README.md#understand) · [Install](docs/parts/memory-digest/README.md#install) · [Configure](docs/parts/memory-digest/README.md#configure) |
| [RAG Orchestrator](docs/parts/rag-orchestrator/README.md) | Ask several knowledge sources through one retrieval interface. | [Understand](docs/parts/rag-orchestrator/README.md#understand) · [Install](docs/parts/rag-orchestrator/README.md#install) · [Configure](docs/parts/rag-orchestrator/README.md#configure) |
| [Ontology Sidecar](docs/parts/ontology/README.md) | Trace links between people, projects, decisions and documents without creating a second authority for facts. | [Understand](docs/parts/ontology/README.md#understand) · [Install](docs/parts/ontology/README.md#install) · [Configure](docs/parts/ontology/README.md#configure) |
| [Reasoning Effort](docs/parts/reasoning-effort/README.md) | Match the amount of analysis to uncertainty and risk. | [Understand](docs/parts/reasoning-effort/README.md#understand) · [Install](docs/parts/reasoning-effort/README.md#install) · [Configure](docs/parts/reasoning-effort/README.md#configure) |
| [Recipe Miner](docs/parts/recipe-miner/README.md) | Turn recurring successful work into draft skills for review. | [Understand](docs/parts/recipe-miner/README.md#understand) · [Install](docs/parts/recipe-miner/README.md#install) · [Configure](docs/parts/recipe-miner/README.md#configure) |
| [Practice Loop](docs/parts/practice-loop/README.md) | Convert useful material into a practice task for a person to accept or skip. | [Understand](docs/parts/practice-loop/README.md#understand) · [Install](docs/parts/practice-loop/README.md#install) · [Configure](docs/parts/practice-loop/README.md#configure) |
| [Writing Standard](docs/parts/writing-standard/README.md) | Apply consistent technical writing rules and optionally check them with a linter. | [Understand](docs/parts/writing-standard/README.md#understand) · [Install](docs/parts/writing-standard/README.md#install) · [Configure](docs/parts/writing-standard/README.md#configure) |
| [Orchestration Core](docs/parts/orchestration-core/README.md) | Apply one set of authority, capability and execution rules across connected clients. | [Understand](docs/parts/orchestration-core/README.md#understand) · [Install](docs/parts/orchestration-core/README.md#install) · [Configure](docs/parts/orchestration-core/README.md#configure) |
| [Prime + OMP](docs/parts/prime-omp/README.md) | Coordinate a coding proposal while the host controls final changes. | [Understand](docs/parts/prime-omp/README.md#understand) · [Install](docs/parts/prime-omp/README.md#install) · [Configure](docs/parts/prime-omp/README.md#configure) |
| [Adaptive Parallelism](docs/parts/parallel/README.md) | Split independent work into bounded jobs and return results to one parent. | [Understand](docs/parts/parallel/README.md#understand) · [Install](docs/parts/parallel/README.md#install) · [Configure](docs/parts/parallel/README.md#configure) |
| [Orca Workers](docs/parts/orca/README.md) | Run eligible independent coding tasks using a qualified execution provider. | [Understand](docs/parts/orca/README.md#understand) · [Install](docs/parts/orca/README.md#install) · [Configure](docs/parts/orca/README.md#configure) |
| [Herdr Review Host](docs/parts/herdr/README.md) | Host isolated reviewers while the parent evaluator retains the verdict. | [Understand](docs/parts/herdr/README.md#understand) · [Install](docs/parts/herdr/README.md#install) · [Configure](docs/parts/herdr/README.md#configure) |
| [Worker Identity and Reconnect](docs/parts/worker-transport/README.md) | Reconnect to a job without confusing worktrees or recording duplicate events. | [Understand](docs/parts/worker-transport/README.md#understand) · [Install](docs/parts/worker-transport/README.md#install) · [Configure](docs/parts/worker-transport/README.md#configure) |
| [Messaging Bridge](docs/parts/messaging/README.md) | Connect a chat platform to an existing agent endpoint. | [Understand](docs/parts/messaging/README.md#understand) · [Install](docs/parts/messaging/README.md#install) · [Configure](docs/parts/messaging/README.md#configure) |
| [Machine Roles](docs/parts/topology/README.md) | Choose which machine owns data, which runs jobs and which serves as a gateway. | [Understand](docs/parts/topology/README.md#understand) · [Install](docs/parts/topology/README.md#install) · [Configure](docs/parts/topology/README.md#configure) |
| [Verified Maintenance](docs/parts/maintenance/README.md) | Gate periodic improvement work on a successful backup and human review. | [Understand](docs/parts/maintenance/README.md#understand) · [Install](docs/parts/maintenance/README.md#install) · [Configure](docs/parts/maintenance/README.md#configure) |
| [Installer and Rollback](docs/parts/installer/README.md) | Preview an installation, verify managed files and recover an earlier version. | [Understand](docs/parts/installer/README.md#understand) · [Install](docs/parts/installer/README.md#install) · [Configure](docs/parts/installer/README.md#configure) |
| [Orchestration Protocol](docs/parts/protocol/README.md) | Give clients and the core one versioned format for requests and results. | [Understand](docs/parts/protocol/README.md#understand) · [Install](docs/parts/protocol/README.md#install) · [Configure](docs/parts/protocol/README.md#configure) |
| [Adapter SDK](docs/parts/adapter-sdk/README.md) | Connect a new harness by translating events and declaring capabilities. | [Understand](docs/parts/adapter-sdk/README.md#understand) · [Install](docs/parts/adapter-sdk/README.md#install) · [Configure](docs/parts/adapter-sdk/README.md#configure) |
| [Harness Adapters](docs/parts/adapters/README.md) | Connect one supported client to shared services using its own event format. | [Understand](docs/parts/adapters/README.md#understand) · [Install](docs/parts/adapters/README.md#install) · [Configure](docs/parts/adapters/README.md#configure) |
| [Adapter Conformance Tests](docs/parts/conformance/README.md) | Check that a client follows the shared protocol without contacting a model provider. | [Understand](docs/parts/conformance/README.md#understand) · [Install](docs/parts/conformance/README.md#install) · [Configure](docs/parts/conformance/README.md#configure) |
| [Reply Register Router](docs/parts/reply-register/README.md) | Select a concise answer, explanation, procedure, document or editing style. | [Understand](docs/parts/reply-register/README.md#understand) · [Install](docs/parts/reply-register/README.md#install) · [Configure](docs/parts/reply-register/README.md#configure) |
| [Caveman](docs/parts/caveman/README.md) | Shorten replies with Lite, Full or Ultra while preserving warnings. | [Understand](docs/parts/caveman/README.md#understand) · [Install](docs/parts/caveman/README.md#install) · [Configure](docs/parts/caveman/README.md#configure) |
| [Humanizer](docs/parts/humanizer/README.md) | Edit prose for natural voice without changing facts or certainty. | [Understand](docs/parts/humanizer/README.md#understand) · [Install](docs/parts/humanizer/README.md#install) · [Configure](docs/parts/humanizer/README.md#configure) |

</details>

## See one change without installing anything

A release note says “The import tool accepts CSV and PDF.” Only CSV has been verified. Ask an assistant to review that sentence without editing it.

1. Open the [sample workspace](docs/parts/examples/icm-demo/START.md) and follow the review link.
2. If your chat cannot read files, paste the review instructions and draft into it. Compare the draft against the single verified fact. Which part needs evidence?
3. A useful response flags PDF as unverified, suggests “The import tool accepts CSV” and leaves the file alone.

[ICM](docs/parts/icm/README.md) limits what the reviewer reads. The [Constitution](docs/parts/constitution/README.md) explains why a suggestion stays separate from permission to edit. [Follow the same project through a coding change](docs/ARCHITECTURE.md) to see when workers and reviewers become useful.

## Install with your agent

Paste the GitHub repository link alongside this request.

> Install StarLotus from the linked repository for my current project. Follow docs/UNIVERSAL-INSTALL.md, preview all compatible packs, preserve my settings, apply the approved changes and verify the result.

**Want less?** Replace "all compatible packs" with "only the reasoning profile" or "only constitution and icm". [Universal installer and controls](docs/UNIVERSAL-INSTALL.md) | [Browse 43 parts](docs/parts/README.md)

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

Open `starlotus-parts/START.md` inside the selection. Review each file before linking it to your agent. The [catalog](docs/parts/README.md) explains **43 capabilities**. You can select **28** as file packs. These include examples, templates and contracts. The selector leaves host settings and services untouched. Core features such as S0–S4 share the full installation. External services need separate setup.

## Connect a client

For the complete managed installation, follow the [full quick start](docs/QUICK-START.md). Start on one PC, keep personal data outside the installation and connect only the clients and services you need. See [upgrade and removal](docs/UPDATE-AND-REMOVE.md).

| Interface | How it fits |
|---|---|
| Written instructions | Any client that reads prompts or project files can try the guides. |
| Hooks and services | The host supplies the relevant event, permissions or endpoint. |
| Harness adapters | Eight [reference adapters](docs/parts/adapters/README.md) translate native events into the [protocol](docs/parts/protocol/README.md). |
| Shared core | The [core](docs/parts/orchestration-core/README.md) selects how to execute work and how to review it. The host verifies live capabilities. |

![Harnesses connect to a common authority, execution and review layer](assets/harness-fusion-hierarchy.png)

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
