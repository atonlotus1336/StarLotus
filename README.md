# StarLotus

StarLotus gives coding assistants a shared set of project rules, local search with citations, and checks for proposed edits. Start with a disposable project.

[**Try the five-step check**](docs/INDEPENDENT-TRIAL.md) · [Compare results and limitations](docs/EVIDENCE.md) · [Check client support](docs/BENCHMARKS.md#what-works-inside-a-host)

[PowerShell or bash] From a trusted checkout with Python 3.11 or newer

    python -I -S -B installer/lib/trial.py

The trial indexes a sample, checks a citation, follows two links, rejects a missing result and restores temporary settings. It needs no model or account. Start with [Essentials](docs/LOCAL-INTEGRATIONS.md). It includes cited search, an advisory list of known destructive command patterns and local setup. A host hook must enforce any denial. Hermes enforcement is unsupported. The patterns can be bypassed. An unflagged command can still be destructive. Native host registration is opt-in.

**Can it find the right guide?** On [100 development questions](docs/SEARCH-REVIEW.md), the intended guide ranked first 87 times, up from 75. Five first-place hits were lost. Build a fresh snapshot from the original documents to use the new passage boundaries. The [host checks](docs/SEARCH-REVIEW.md#host-evidence) distinguish scripted calls, discovery and missing editor evidence.

**How much can I read?** Search returns whole indexed file passages up to 2,000 characters. In the [guide benchmark](docs/SEARCH-REVIEW.md#complete-passages), 376 of 499 results exceeded the old 800-character limit. Automatic context keeps a 4,096-byte evidence budget. [Managed MCP connections](docs/SEARCH-REVIEW.md#reader-updates) can pick up subsequent reader upgrades on the next call.

**Does it find relevant files?** On [120 additional changes](docs/BLIND-REPAIRS.md#extension-with-120-additional-changes), indexed search found a changed file in the top three 107 times, keyword 91 and weighted search 95. Most of the gain came from pytest.

**Does it help with repairs?** In a [rerun on 100 historical Python issues](docs/REPAIR-RESULTS.md), three models each tried every issue. Original Essentials solved 37 of 300 attempts, revised Essentials solved 28, and keyword search solved 19. The revised policy withheld more patches and reduced observed regressions from 50 to 3. Its estimated gain over keyword was 3 percentage points, with a 95% interval from −1.67 to +8.00.

A [conditional retry](docs/REPAIR-RESULTS.md#conditional-retry-follow-up) passed **36 of 300 attempts across 19 distinct issues**. Nine passes came from a correction. Four of 164 graded patches caused regressions. This exploratory follow-up reused earlier first responses. [Recompute the scores offline](docs/REPAIR-RESULTS.md#check-the-numbers-offline).

**Do better excerpts lead to fixes?** In a [30-change repository pilot](docs/REPOSITORY-STUDY.md), indexed search showed a changed file in 26 cases and keyword search in 18. Essentials changed the selected patch in 7 of 60 paired comparisons against keyword. **None of the 420 condition outcomes solved the task.** The two local models produced 50 edits that passed the parent checks but failed hidden grading. The [paired measurements](docs/repository-pilot.json) include rejections and matched retries.

The [prospective multilingual study](docs/PROSPECTIVE-RETRY.md) targets 300 distinct issues across five languages. As of 28 December 2026, **0 of 300 issues were enrolled**. Performance on unseen issues remains unmeasured.

**How does a host control workers?** The [execution provider pack](modules/execution-providers/README.md#optional-owner-controls) supports revocable grants without scheduled expiry, shared restrictions, sandbox checks and verified reviewer instructions. Hosts opt in and still approve each job. [Read the limits of the provider trials](docs/REPAIR-RESULTS.md#provider-timing-checks).

Earlier results were mixed. In a [30-issue comparison](docs/PAIRED-ISSUES.md#thirty-upstream-issues) with GPT-OSS 120B, keyword search passed 18 of 90 attempts and Essentials passed 16. Both solved seven distinct issues. [Matched controls](docs/PAIRED-ISSUES.md#guard-only-regression-audit) also show a regression warning for guard guidance.

In a separate [32-task local study](docs/UNSEEN-REPAIRS.md), indexed search retrieved the changed file 22 times and keyword search 16 times. Each method solved the same one task.

For a coding task, [attach a project snapshot](docs/REPAIR-WORKFLOW.md), look up an exact symbol or related tests, and check the proposed edit against the project. Daily counters are opt-in and local.

Use Essentials when you need [citations, relationship paths](docs/EVIDENCE.md#when-provenance-changes-the-answer) or reversible setup. Keep regression tests in the loop.

[Test feedback and one retry](docs/REPAIR-LOOP.md) · [Five multi-file reference fixes](docs/PAIRED-ISSUES.md#five-multi-file-reference-fixes) · [API selection](docs/API-REPAIRS.md) · [Two-file trials](docs/PROJECT-TRIALS.md) · [Six upstream bugs](docs/REPAIR-DECISIONS.md#six-upstream-bugs) · [Bounded repairs](docs/BLIND-REPAIRS.md#bounded-repair-trial) · [Earlier Click pilots](docs/PAIRED-ISSUES.md#earlier-click-pilot)

[Automatic context](docs/AUTOMATIC-CONTEXT.md) · [DeepSeek Harness](tools/dsh/README.md) · [Integration checks](docs/CRITIQUE-REVIEW.md) · [Local setup comparison](docs/LEVEL-TRIALS.md)

[**Install StarLotus**](#install-starlotus) · [Experimental presets](#experimental-presets) · [Module catalogue](#module-catalogue) · [Configuration and removal](#configuration-and-removal) · [Advanced documentation](#advanced-documentation)

<a href="assets/starlotus-map.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="assets/starlotus-map-mobile.webp">
    <img src="assets/starlotus-map.webp" alt="Eight clients can connect to a shared core. It selects who can work and how to review the result. The client runs permitted work and reports evidence or gaps." width="100%">
  </picture>
</a>

[Open the full diagram](assets/starlotus-map.webp) · [Walk through a task](docs/ARCHITECTURE.md#when-is-the-task-done)

**Try it before installing.** [Run the offline demonstrations](docs/DEMONSTRATIONS.md)
to check individual packs or the full catalog. Start with a missing link in a
retrieval chain, then try an approved worker task in a temporary project.

<a name="install-with-your-agent"></a>

## Install StarLotus

**Start with Essentials.** Run the tools directly from the checkout or a small ZIP. The three optional project setups use the [same project installer](docs/UNIVERSAL-INSTALL.md). Preview changes before applying them.

| Choose | When to use it | What you get |
|---|---|---|
| [**Essentials**](docs/LOCAL-INTEGRATIONS.md) | I want a small starting point. | Cited search, advisory command review and native setup. |
| [**Experimental**](#experimental-presets) guidance presets | I want task instructions. | One optional level with 3 to 11 packs. |
| [**Custom**](docs/UNIVERSAL-INSTALL.md#custom) | I know which features I want. | Individual packs and their required files. |
| [**Full**](docs/UNIVERSAL-INSTALL.md#full) | I want every selectable pack and the shared core. | All 37 packs plus the managed core. External services need separate setup. |

[Give the task to a coding agent](docs/UNIVERSAL-INSTALL.md#give-this-to-a-coding-agent) · [Run it yourself](docs/UNIVERSAL-INSTALL.md#run-it-yourself) · [Try an example without installing](#see-one-change-without-installing-anything)

<a name="how-many-layers-should-a-local-model-start-with"></a>
<a name="choose-a-level-for-your-local-llm"></a>

<a name="recommended-builds"></a>

## Experimental presets

Levels 1–5 are experimental prompt text and token-budget presets. Choose by task. Model size has no validated mapping to a level. Higher levels carry no accuracy guarantee. In one eight-task Qwen3 1.7B trial, indexed search used 1,429 input tokens and solved 2 tasks. Levels 1 and 3 solved 1 each. Full used 10,621 input tokens (7.4× search) and solved 3.

**Choose by task.** Start with the smallest set that supports the work. Each level includes the earlier packs. [Compare the guidance overhead](docs/LEVEL-TRIALS.md) before adding more.

| Task | Setup instructions | Total packs | Guidance included |
|---|---|---:|---|
| Follow a brief | [Level 1 · Focus](docs/LOCAL-MODELS.md#level-1) | 3 | Keep one task in focus |
| Validate a draft | [Level 2 · Checks](docs/LOCAL-MODELS.md#level-2) | 5 | Check a small edit |
| Find evidence | [Level 3 · Retrieval](docs/LOCAL-MODELS.md#level-3) | 7 | Find the right source |
| Review a change | [Level 4 · Review](docs/LOCAL-MODELS.md#level-4) | 9 | Review edits before writing |
| Compare approaches | [Level 5 · Reasoning](docs/LOCAL-MODELS.md#level-5) | 11 | Compare competing options |

[Compare levels and copy a command](docs/LOCAL-MODELS.md) · These are suggestions for coding tasks. Choose a smaller setup if your client has limited tools or context. **Level 5** includes 11 packs. Choose **Full** for all 37 and the core.

<a name="upgrade-catalog"></a>
<a name="choose-your-upgrades"></a>
<a name="start-with-one-part"></a>

## Module catalogue

The 52 entries include 27 exports with code, 10 guidance or example exports, 12 full-kit components and 3 external or design entries. The 27 include Prime/OMP contract utilities and n8n templates. A script in an export does not imply a working host connection.

The eight adapter entries include request translators for Codex, Claude Code, OpenCode, Pi, MOA and Antigravity, Hermes profile checks and Cursor hook scripts. Native registration, host approval and a successful live call are separate checks.

The orchestration core evaluates policy in memory and can read its catalog, persist session memory and call bound local tools. Worker execution and external review need host callbacks. A provider-free check verifies decisions without running a model.

The **52 parts** are grouped by what they do. Browse the nine categories in any order. The shared interoperability tools connect clients across categories.

For a [Custom install](docs/UNIVERSAL-INSTALL.md#custom), choose the parts you need across any categories. For example, **Level 1** combines Constitution from Foundation, ICM Workspace from Context management and Caveman from Adaptive communication. You can also select just one of them.

Select a name or **Understand** to learn how a part helps. **Install** explains what ships with it. **Configure** shows which settings you can change.

[Foundation](#foundation) · [Context](#context-management) · [Memory](#memory-and-knowledge) · [Reasoning](#cognitive-enhancement) · [Safety](#safety-and-governance)<br>
[Orchestration](#agent-orchestration) · [Performance](#performance-and-scaling) · [Automation](#infrastructure-and-automation) · [Communication](#adaptive-communication) · [Shared tools](#harness-interoperability)

### How to choose

The guides cover different decisions. Follow [a draft through an n8n workflow](docs/parts/n8n/README.md#understand), [trace a missing source in MARM](docs/parts/marm/README.md#understand) or [compare three versions of one status update](docs/parts/caveman/README.md#understand). If a name is unfamiliar, see [the glossary](docs/ARCHITECTURE.md#terms-you-will-see).

| Your first question | Follow this path |
|---|---|
| Can I use these ideas in an ordinary chat? | Try [Constitution](docs/parts/constitution/README.md), [Master Index](docs/parts/master-index/README.md) or [ICM](docs/parts/icm/README.md) with sample text. |
| Which parts handle memory? | [MemoryWeaver](docs/parts/memoryweaver/README.md) stores records. [Memory Digest](docs/parts/memory-digest/README.md) brings recent pointers into a session. [Session Continuity](docs/parts/session-continuity/README.md) carries one unfinished task to another assistant. [MARM](docs/parts/marm/README.md) searches local records and follows cited links. |
| Who does the work and who checks it? | Compare [T0–T4](docs/parts/execution-router/README.md) with [S0–S4](docs/parts/review/README.md). Try the [two-job walkthrough](docs/ARCHITECTURE.md). |
| Can I change how the agent writes? | Choose the [Adaptive Communication Layer](docs/parts/adaptive-communication/README.md) or [choose one of its components](#adaptive-communication-components). |

**How to read delivery labels**

- **Pack, index template, pilot example, templates or contract only** — 37 selections can be exported. Read the description to see whether the files contain executable tools, instructions or an example.
- **Full kit or included in core** — keep shared libraries together. A host is the application that supplies events, permissions and live services.
- **External host, external service or design only** — the guide describes the requirements. Obtain or build the runtime separately.

<a name="01--foundation"></a>

### Foundation

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Constitution](docs/parts/constitution/README.md) | Resolve conflicting instructions and decide what counts as evidence. | Pack | [Understand](docs/parts/constitution/README.md#understand) · [Install](docs/parts/constitution/README.md#install) · [Configure](docs/parts/constitution/README.md#configure) |
| [Methodology Charter](docs/parts/methodology/README.md) | Set a repeatable process for planning, checking work and reporting gaps. | Pack | [Understand](docs/parts/methodology/README.md#understand) · [Install](docs/parts/methodology/README.md#install) · [Configure](docs/parts/methodology/README.md#configure) |
| [Master Index](docs/parts/master-index/README.md) | Find the right skill or reference by name and task. Keep a single canonical path per entry. | Index template | [Understand](docs/parts/master-index/README.md#understand) · [Install](docs/parts/master-index/README.md#install) · [Configure](docs/parts/master-index/README.md#configure) |

<a name="02--context-management"></a>

### Context management

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [ICM Workspace](docs/parts/icm/README.md) | Organize a project into stages so an agent opens only the context needed for the current step. | Pilot example | [Understand](docs/parts/icm/README.md#understand) · [Install](docs/parts/icm/README.md#install) · [Configure](docs/parts/icm/README.md#configure) |
| [Retrieval Playbook](docs/parts/retrieval-playbook/README.md) | Decide when to look in a skill index, memory, a document or a relationship graph. | Pack | [Understand](docs/parts/retrieval-playbook/README.md#understand) · [Install](docs/parts/retrieval-playbook/README.md#install) · [Configure](docs/parts/retrieval-playbook/README.md#configure) |

<a name="03--memory-and-knowledge"></a>

### Memory and knowledge

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [MemoryWeaver](docs/parts/memoryweaver/README.md) | Carry decisions and their sources across sessions in a local store. | Pack | [Understand](docs/parts/memoryweaver/README.md#understand) · [Install](docs/parts/memoryweaver/README.md#install) · [Configure](docs/parts/memoryweaver/README.md#configure) |
| [Memory Digest](docs/parts/memory-digest/README.md) | Give a new session a short summary of recent memory. | Pack | [Understand](docs/parts/memory-digest/README.md#understand) · [Install](docs/parts/memory-digest/README.md#install) · [Configure](docs/parts/memory-digest/README.md#configure) |
| [Session Continuity](docs/parts/session-continuity/README.md) | Resume one approved task in another assistant with the evidence and open questions intact. | Pack | [Understand](docs/parts/session-continuity/README.md#understand) · [Install](docs/parts/session-continuity/README.md#install) · [Configure](docs/parts/session-continuity/README.md#configure) |
| [RAG Orchestrator](docs/parts/rag-orchestrator/README.md) | Ask several knowledge sources through one retrieval interface. | External service | [Understand](docs/parts/rag-orchestrator/README.md#understand) · [Install](docs/parts/rag-orchestrator/README.md#install) · [Configure](docs/parts/rag-orchestrator/README.md#configure) |
| [MARM Retrieval](docs/parts/marm/README.md) | Search scoped records, find documents and follow up to three explicit links with a citation for each step. | Pack | [Understand](docs/parts/marm/README.md#understand) · [Install](docs/parts/marm/README.md#install) · [Configure](docs/parts/marm/README.md#configure) |
| [Knowledge Graph](docs/parts/knowledge-graph/README.md) | Join a document to linked records, cite each step and show where the evidence ends. | Pack | [Understand](docs/parts/knowledge-graph/README.md#understand) · [Install](docs/parts/knowledge-graph/README.md#install) · [Configure](docs/parts/knowledge-graph/README.md#configure) |
| [Ontology Sidecar](docs/parts/ontology/README.md) | Trace links between people, projects, decisions and documents without creating a second authority for facts. | Design only | [Understand](docs/parts/ontology/README.md#understand) · [Install](docs/parts/ontology/README.md#install) · [Configure](docs/parts/ontology/README.md#configure) |

<a name="04--cognitive-enhancement"></a>

### Cognitive enhancement

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Reasoning Effort](docs/parts/reasoning-effort/README.md) | Match the amount of analysis to uncertainty and risk. | Pack | [Understand](docs/parts/reasoning-effort/README.md#understand) · [Install](docs/parts/reasoning-effort/README.md#install) · [Configure](docs/parts/reasoning-effort/README.md#configure) |
| [Reasoning Shapes](docs/parts/reasoning-shapes/README.md) | Choose one of four reasoning methods for comparing alternatives or checking an answer. | Pack | [Understand](docs/parts/reasoning-shapes/README.md#understand) · [Install](docs/parts/reasoning-shapes/README.md#install) · [Configure](docs/parts/reasoning-shapes/README.md#configure) |
| [Recipe Miner](docs/parts/recipe-miner/README.md) | Turn recurring successful work into draft skills for review. | Pack | [Understand](docs/parts/recipe-miner/README.md#understand) · [Install](docs/parts/recipe-miner/README.md#install) · [Configure](docs/parts/recipe-miner/README.md#configure) |
| [Practice Loop](docs/parts/practice-loop/README.md) | Convert useful material into a practice task for a person to accept or skip. | Pack | [Understand](docs/parts/practice-loop/README.md#understand) · [Install](docs/parts/practice-loop/README.md#install) · [Configure](docs/parts/practice-loop/README.md#configure) |

For technical prose and procedures, see [Writing Standard](#adaptive-communication-components) under Adaptive Communication Layer.

<a name="05--safety-and-governance"></a>

### Safety and governance

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Command Guards](docs/parts/guards/README.md) | Check potentially destructive commands before they run. | Pack | [Understand](docs/parts/guards/README.md#understand) · [Install](docs/parts/guards/README.md#install) · [Configure](docs/parts/guards/README.md#configure) |
| [Review Evaluator · S0–S4](docs/parts/review/README.md) | Set review depth independently from the execution tier. | Included in core | [Understand](docs/parts/review/README.md#understand) · [Install](docs/parts/review/README.md#install) · [Configure](docs/parts/review/README.md#configure) |
| [Goals and Goalposts](docs/parts/goalposts/README.md) | Give long jobs a finite endpoint, evidence checks and a stopping rule. | Included in core | [Understand](docs/parts/goalposts/README.md#understand) · [Install](docs/parts/goalposts/README.md#install) · [Configure](docs/parts/goalposts/README.md#configure) |

[Back to Choose your upgrades](#choose-your-upgrades) · [Install with your agent](#install-with-your-agent)

<a name="06--agent-orchestration"></a>

### Agent orchestration

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Orchestration Core](docs/parts/orchestration-core/README.md) | Apply one set of authority, capability and execution rules across connected clients. | Full kit | [Understand](docs/parts/orchestration-core/README.md#understand) · [Install](docs/parts/orchestration-core/README.md#install) · [Configure](docs/parts/orchestration-core/README.md#configure) |
| [Execution Router · T0–T4](docs/parts/execution-router/README.md) | Choose direct tools, a native agent, a bounded worker, coordinated workers or authorized autonomy. | Included in core | [Understand](docs/parts/execution-router/README.md#understand) · [Install](docs/parts/execution-router/README.md#install) · [Configure](docs/parts/execution-router/README.md#configure) |
| [Prime + OMP](docs/parts/prime-omp/README.md) | Coordinate a coding proposal while the host controls final changes. | Contract only | [Understand](docs/parts/prime-omp/README.md#understand) · [Install](docs/parts/prime-omp/README.md#install) · [Configure](docs/parts/prime-omp/README.md#configure) |
| [Execution Providers](docs/parts/execution-providers/README.md) | Test a provider before handing it work and avoid duplicate jobs when a launch reply goes missing. | Pack | [Understand](docs/parts/execution-providers/README.md#understand) · [Install](docs/parts/execution-providers/README.md#install) · [Configure](docs/parts/execution-providers/README.md#configure) |
| [Profile Manager](docs/parts/profile-manager/README.md) | Switch working roles with separate session notes and tool rules, then restore the previous role. | Pack | [Understand](docs/parts/profile-manager/README.md#understand) · [Install](docs/parts/profile-manager/README.md#install) · [Configure](docs/parts/profile-manager/README.md#configure) |

<a name="performance-tools"></a>
<a name="07--performance-and-scaling"></a>

### Performance and scaling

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

<a name="08--infrastructure-and-automation"></a>

### Infrastructure and automation

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Messaging Bridge](docs/parts/messaging/README.md) | Connect a chat platform to an existing agent endpoint. | Pack | [Understand](docs/parts/messaging/README.md#understand) · [Install](docs/parts/messaging/README.md#install) · [Configure](docs/parts/messaging/README.md#configure) |
| [n8n Workflows](docs/parts/n8n/README.md) | Check access to your n8n server and see how to schedule a draft for review. | Templates | [Understand](docs/parts/n8n/README.md#understand) · [Install](docs/parts/n8n/README.md#install) · [Configure](docs/parts/n8n/README.md#configure) |
| [Machine Roles](docs/parts/topology/README.md) | Choose which machine owns data, which runs jobs and which serves as a gateway. | Pack | [Understand](docs/parts/topology/README.md#understand) · [Install](docs/parts/topology/README.md#install) · [Configure](docs/parts/topology/README.md#configure) |
| [Live Operations](docs/parts/live-operations/README.md) | Detect an outage, retry the connection and report when the service responds again. | Pack | [Understand](docs/parts/live-operations/README.md#understand) · [Install](docs/parts/live-operations/README.md#install) · [Configure](docs/parts/live-operations/README.md#configure) |
| [Project Extensions](docs/parts/project-extensions/README.md) | Catch missing comic pages, unresolved Ren’Py jumps and JSON errors in one selected project. | Pack | [Understand](docs/parts/project-extensions/README.md#understand) · [Install](docs/parts/project-extensions/README.md#install) · [Configure](docs/parts/project-extensions/README.md#configure) |
| [Verified Maintenance](docs/parts/maintenance/README.md) | Gate periodic improvement work on a successful backup and human review. | Pack | [Understand](docs/parts/maintenance/README.md#understand) · [Install](docs/parts/maintenance/README.md#install) · [Configure](docs/parts/maintenance/README.md#configure) |

<a name="09--adaptive-communication"></a>

### Adaptive communication

| Part | What changes | Delivery | Guide |
|---|---|---|---|
| [Adaptive Communication Layer](docs/parts/adaptive-communication/README.md) | Choose a reply style per turn with one router, three writing guides and shared preferences. | Pack | [Understand](docs/parts/adaptive-communication/README.md#understand) · [Install](docs/parts/adaptive-communication/README.md#install) · [Configure](docs/parts/adaptive-communication/README.md#configure) |
| [Learning Hooks](docs/parts/learning-hooks/README.md) | Practice with a short lesson after eligible chat replies while keeping code and data unchanged. | Pack | [Understand](docs/parts/learning-hooks/README.md#understand) · [Install](docs/parts/learning-hooks/README.md#install) · [Configure](docs/parts/learning-hooks/README.md#configure) |

<a name="adaptive-communication-components"></a>

#### Adaptive Communication Layer components

The layer includes all four components below. Choose the layer for the complete setup, or use a component's **Install** link to select it individually. The Reply Register Router chooses one style hint per turn. The three writing guides describe how to apply that style.

| Component | What it does | Delivery | Guide |
|---|---|---|---|
| [Reply Register Router](docs/parts/reply-register/README.md) | Select a concise answer, explanation, procedure, document or editing style. | Included · selectable | [Understand](docs/parts/reply-register/README.md#understand) · [Install](docs/parts/reply-register/README.md#install) · [Configure](docs/parts/reply-register/README.md#configure) |
| [Caveman](docs/parts/caveman/README.md) | Shorten replies with Lite, Full or Ultra while preserving warnings. | Included · selectable | [Understand](docs/parts/caveman/README.md#understand) · [Install](docs/parts/caveman/README.md#install) · [Configure](docs/parts/caveman/README.md#configure) |
| [Humanizer](docs/parts/humanizer/README.md) | Edit prose for natural voice without changing facts or certainty. | Included · selectable | [Understand](docs/parts/humanizer/README.md#understand) · [Install](docs/parts/humanizer/README.md#install) · [Configure](docs/parts/humanizer/README.md#configure) |
| [Writing Standard](docs/parts/writing-standard/README.md) | Apply consistent technical writing rules and optionally check them with a linter. | Included · selectable | [Understand](docs/parts/writing-standard/README.md#understand) · [Install](docs/parts/writing-standard/README.md#install) · [Configure](docs/parts/writing-standard/README.md#configure) |

<a name="shared--harness-interoperability"></a>

### Harness interoperability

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

## Configuration and removal

Reopen your project after installation. For a generic client, attach `STARLOTUS.md` as project instructions. [Check which rules loaded](docs/UNIVERSAL-INSTALL.md#what-the-host-reads) in a new session.

| I want to… | Where to go |
|---|---|
| Change how often a pack runs | [Auto, On, Watch and Off](docs/PACK-CONTROLS.md). New packs start in Auto. |
| Add or remove a pack, undo a selection or detach the project | [Project controls](docs/UNIVERSAL-INSTALL.md#change-your-mind) |
| Recover a project or remove the managed core | [Recovery and storage](docs/UNIVERSAL-INSTALL.md#recovery-and-storage) · [Core lifecycle](docs/UPDATE-AND-REMOVE.md) |

## Advanced documentation

- [Advanced profiles](docs/UNIVERSAL-INSTALL.md#advanced-profiles) group packs for a Custom install. [Export a portable ZIP](GETTING-STARTED.md) to share a selection without changing a project.
- [Architecture](docs/ARCHITECTURE.md) explains how requests reach workers and reviewers. [Client adapters](modules/adapters/README.md) describe what each host can connect.
- [Managed core setup](docs/QUICK-START.md) covers a separate runtime installation. [Installing alongside an earlier kit](GETTING-STARTED.md#installing-alongside-an-earlier-kit) explains how to keep its data separate.

## See one change without installing anything

A release note says “The import tool accepts CSV and PDF.” Only CSV has been verified. Ask an assistant to review that sentence without editing it.

1. Open the [sample workspace](docs/parts/examples/icm-demo/START.md) and follow the review link.
2. If your chat cannot read files, paste the review instructions and draft into it. Compare the draft against the single verified fact. Which part needs evidence?
3. A useful response flags PDF as unverified, suggests “The import tool accepts CSV” and leaves the file alone.

[ICM](docs/parts/icm/README.md) limits what the reviewer reads. The [Constitution](docs/parts/constitution/README.md) explains why a suggestion stays separate from permission to edit. [Follow the same project through a coding change](docs/ARCHITECTURE.md) to see when workers and reviewers become useful.

## Connect a client

For the complete managed installation, follow the [full quick start](docs/QUICK-START.md). Start on one PC, keep personal data outside the installation and connect only the clients and services you need. See [upgrade and removal](docs/UPDATE-AND-REMOVE.md).

| Interface | How it fits |
|---|---|
| Written instructions | Any client that reads prompts or project files can try the guides. |
| Hooks and services | The host supplies the relevant event, permissions or endpoint. |
| Harness adapters | Eight [reference adapters](docs/parts/adapters/README.md) translate native events into the [protocol](docs/parts/protocol/README.md). |
| Shared core | The [core](docs/parts/orchestration-core/README.md) selects how to execute work and how to review it. The host verifies live capabilities. |

See [how a request moves through the shared core](docs/ARCHITECTURE.md#how-the-harness-works) and [what each adapter supports](modules/adapters/README.md).

[PowerShell] Run advisory command review through its own 67 tests before connecting it. In its self-test, 67 cases exercise the included policy. Test enforcement separately on your host.

```powershell
python -B modules/guards/test-dry-run-gate.py
```

## What stays separate

- The maintainer snapshot stays in the private source repository. The public distribution and recipient ZIP exclude it. Install your own runtimes and configure access locally.
- The portable [Prime + OMP contract](docs/parts/prime-omp/README.md) requires a separate live bridge. Parallel workers and reviewer processes require host qualification.
- [MARM](docs/parts/marm/README.md) includes a standalone local search tool. Connect your own ranker for semantic search beyond aliases and keywords.
- Review the [release sequence](docs/parts/ROADMAP.md) to see how the next packages fit together.

> **Open source under GNU GPL version 3.** You may use StarLotus commercially, modify it, and redistribute it under the terms of the license. Read the [license](LICENSE), [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md).

Maintainers should read [AGENTS.md](AGENTS.md) and the Git-only file `KIT-MAINTENANCE.md` before changing the distribution.
