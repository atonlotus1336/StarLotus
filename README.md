# StarLotus

Give a coding assistant local search with source citations, advisory command review and project rules you can remove. Start with a disposable project.

[Install](#install-starlotus) · [Explore the modules](#module-catalogue) · [See a worked example](#when-is-the-task-done) · [Check the results](#what-the-evidence-shows)

[Either] Try the [five-step check](docs/INDEPENDENT-TRIAL.md) from a trusted checkout with Python 3.11 or newer.

    python -I -S -B installer/lib/trial.py

The trial builds a sample index, checks a citation, follows two links, rejects missing evidence and restores temporary settings. It needs no account or model. The [command guard](modules/guards/README.md) has its own 67 tests.

## How StarLotus works

The shared core recommends **who should do the work** and **which checks it needs**. Your coding assistant runs the actions its host permits and reports what the checks proved.

<a href="assets/starlotus-map.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="assets/starlotus-map-mobile.webp">
    <img src="assets/starlotus-map.webp" alt="Clients connect to the shared core for routing and review. The client runs permitted work and reports its results." width="100%">
  </picture>
</a>

[Open the full diagram](assets/starlotus-map.webp) · [Follow a request through the core](docs/ARCHITECTURE.md)

<a name="install-with-your-agent"></a>

## Install StarLotus

| Setup | Choose it for | Included in a fresh project |
|---|---|---|
| [**Essentials**](docs/UNIVERSAL-INSTALL.md#essentials) | Everyday coding | Project rules, local search and command review |
| [**Advanced**](docs/UNIVERSAL-INSTALL.md#advanced) | Checking proposed edits | Essentials plus execution efficiency tools, draft validation, change previews and project review |

[Either] Preview Essentials from the full checkout. Replace the path with an existing project outside StarLotus. Use `advanced` for the second setup.

    python -B installer/integrate.py --project "../my-project" --setup essentials

Review the proposed files and clients. Follow [apply, verify and undo](docs/UNIVERSAL-INSTALL.md#apply-and-verify) or [give the setup to your agent](docs/UNIVERSAL-INSTALL.md#give-this-to-a-coding-agent). Existing selections are retained by default. The small [Essentials ZIP](docs/LOCAL-INTEGRATIONS.md) runs standalone tools without the project installer.

[Either] Run the guard before connecting it. In its self-test, 67 cases exercise the included policy.

    python -B modules/guards/test-dry-run-gate.py

**Host limits.** Native registration is opt-in. The command guard is an advisory list of known destructive patterns. It can be bypassed. Enforcement requires a host hook and is unsupported on Hermes. [Check client support](docs/BENCHMARKS.md#what-works-inside-a-host) before relying on an integration.

<a name="experimental-presets"></a>
<a name="how-many-layers-should-a-local-model-start-with"></a>
<a name="choose-a-level-for-your-local-llm"></a>
<a name="recommended-builds"></a>

## Five local LLM levels

**Start with Auto.** It picks a level, reply budget and writing style in either setup. Prefer a fixed level? Choose by task with `--level 1` through `--level 5`.

[Either] Preview a task without a model or file changes.

    echo find callers | python -B installer/lib/assistance.py

| Level | Task | Reply tokens |
|---|---|---:|
| [1 · Focus](docs/LOCAL-MODELS.md#level-1) | Answer a short question | 96 |
| [2 · Validation](docs/LOCAL-MODELS.md#level-2) | Check an edit and its boundaries | 160 |
| [3 · Retrieval](docs/LOCAL-MODELS.md#level-3) | Verify a source or caller | 224 |
| [4 · Review](docs/LOCAL-MODELS.md#level-4) | Investigate a regression | 320 |
| [5 · Coordination](docs/LOCAL-MODELS.md#level-5) | Verify related changes together | 448 |

Use `--reply` for a different allowance, `--reply-style off` to skip writing guidance or `--progressive` to keep L1 prompts fixed and scale deterministic verification across levels. Levels never grant permissions. [Use Auto in a project](docs/LOCAL-MODELS.md#use-guidance-in-a-project) · [Index Python files](docs/REPAIR-WORKFLOW.md#find-code-before-an-edit) · [Measure ordinary work](docs/REPOSITORY-STUDY.md#ordinary-sessions)

In a [small repeated pilot](docs/LEVEL-PROFILES.md), the defaults used 12.7% fewer total tokens than the shared policy. Coding results varied by model and level.

For repeated prompts, a host can [reuse one local worker](docs/TASK-RUNTIME.md). Across nine client configurations on two systems, median guidance time was 211 to 214 ms with a fresh process and about 1 ms with a warm worker. The first prompt still pays startup. Model accuracy varied.

<a name="see-one-change-without-installing-anything"></a>

## When is the task done?

> Warn people about unverified file types. Keep CSV imports working.

The assistant tests a CSV file and it loads. **One check is still missing.** The assistant needs to try an unverified file type and confirm that the warning appears.

<a href="assets/task-example.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="assets/task-example-mobile.webp">
    <img src="assets/task-example.webp" alt="CSV still imports, but nobody has tried an unverified file type. The warning check is still open." width="100%">
  </picture>
</a>

[Change Preview](docs/parts/change-preview/README.md#understand) shows the proposed edit. [Goals and Goalposts](docs/parts/goalposts/README.md#understand) keeps both checks in view. [Project Review](docs/parts/project-review/README.md#understand) lets a person approve the change and keep a backup.

[Try the read-only version](docs/parts/examples/icm-demo/START.md) or [walk through both requests](docs/ARCHITECTURE.md#one-request-two-possible-jobs).

## What the evidence shows

- **Local guidance is optional.** Across four runs of eight short tasks, prompt-only search alone passed 10/32 cases, Auto passed 9/32 and Level 3 passed 10/32. [Results and replay](docs/ADAPTIVE-RESULTS.md)
- **Opt-in progressive verification.** With `--progressive` across four local models on [20 unseen multi-file tasks](docs/PROGRESSIVE-LEVELS.md), single-bug held-out passes scaled monotonically from 9/48 (L1) to 26/48 (L5) versus 14/48 for legacy L5, and L5 decomposition solved 11/32 two-bug tasks versus 0/32 at L1–L4.
- **MemoryWeaver search.** On 4,191 public questions, the [free-text fix](docs/LOCAL-INTEGRATIONS.md#free-text-search) raised the share with a relevant result in the top ten from 31.0% to 44.2%. Optional vector search, including e-means, stays off by default.
- **Guide search improved.** On [100 development questions](docs/SEARCH-REVIEW.md), revised search ranked the intended guide first 87 times versus 73 with earlier search. It ranked in the top three 97 times versus 91.
- **Coding gains remain unproven.** In [30 Python issues](docs/DECISION-RESULTS.md), models chose an upstream file 47/60 times with Essentials, 45 with keyword and 39 with stock search. Each condition passed 1/12 gradable attempts. Essentials had three regressions versus one each for the others.

<a name="upgrade-catalog"></a>
<a name="choose-your-upgrades"></a>
<a name="start-with-one-part"></a>

## Module catalogue

Expand a group for a worked diagram and a short explanation of each part. Select a name for its illustrated guide, installation steps and settings.

The [complete catalogue](docs/parts/README.md) covers **52 parts**, 37 selections and nine profiles. Essentials and Advanced cover the supported starter packs. Other packs are optional previews. External services and hosts need separate setup.

<a name="how-to-choose"></a>

[Compare delivery types](docs/parts/README.md#how-to-choose) · [Choose specific packs](docs/UNIVERSAL-INSTALL.md#custom) · [Preview all 37 packs and the shared core](docs/UNIVERSAL-INSTALL.md#full)

<a name="01--foundation"></a>
<a name="foundation"></a>
<details>
<summary><strong>01 · Foundation</strong> — Which instruction wins?</summary>

<a href="docs/parts/figures/constitution.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/constitution-mobile.webp">
    <img src="docs/parts/figures/constitution.webp" alt="Who can authorize a release? You asked for a review only. An old note says to publish after tests pass. Ask the owner before publishing or changing the draft." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Constitution](docs/parts/constitution/README.md#understand) | Keep a review read-only even if an older note says to publish. | Pack |
| [Methodology Charter](docs/parts/methodology/README.md#understand) | Define the goal, the checks and what to report if a check fails. | Pack |
| [Master Index](docs/parts/master-index/README.md#understand) | Map each task to one authoritative guide so an agent can find it by name. | Index template |

[Installation and configuration links for this group](docs/parts/README.md#foundation)

</details>

<a name="02--context-management"></a>
<a name="context-management"></a>
<details>
<summary><strong>02 · Context management</strong> — Which files should the assistant open?</summary>

<a href="docs/parts/figures/icm.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/icm-mobile.webp">
    <img src="docs/parts/figures/icm.webp" alt="How much should a reviewer read? The same project contains research, drafts and review notes. Leave unrelated research closed. Return a suggestion without editing." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [ICM Workspace](docs/parts/icm/README.md#understand) | Give a reviewer the draft and review notes while leaving unrelated research closed. | Pilot example |
| [Retrieval Playbook](docs/parts/retrieval-playbook/README.md#understand) | Choose where to look first for a procedure, a decision or a source document. | Pack |

[Installation and configuration links for this group](docs/parts/README.md#context-management)

</details>

<a name="03--memory-and-knowledge"></a>
<a name="memory-and-knowledge"></a>
<details>
<summary><strong>03 · Memory and knowledge</strong> — Who owns the service our project uses?</summary>

<a href="docs/parts/figures/marm.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/marm-mobile.webp">
    <img src="docs/parts/figures/marm.webp" alt="Fern uses the Import service according to G1. G2 names the Data team as its owner. Both records are needed to support the answer." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [MemoryWeaver](docs/parts/memoryweaver/README.md#understand) | Save why the team chose CSV and where to find the original decision. | Pack |
| [Memory Digest](docs/parts/memory-digest/README.md#understand) | Start a new chat with recent decisions and pointers to their sources. | Pack |
| [Session Continuity](docs/parts/session-continuity/README.md#understand) | Hand another assistant the task, the evidence and the questions still open. | Pack |
| [RAG Orchestrator](docs/parts/rag-orchestrator/README.md#understand) | Query several knowledge sources through one service you connect separately. | External service |
| [MARM Retrieval](docs/parts/marm/README.md#understand) | Follow up to three recorded links and cite each step. Stop at a missing link. | Pack |
| [Knowledge Graph](docs/parts/knowledge-graph/README.md#understand) | Trace a handbook claim through linked records to the team responsible. | Pack |
| [Ontology Sidecar](docs/parts/ontology/README.md#understand) | Explore a proposed way to connect people, projects, decisions and documents. | Design only |

[Installation and configuration links for this group](docs/parts/README.md#memory-and-knowledge)

</details>

<a name="04--cognitive-enhancement"></a>
<a name="cognitive-enhancement"></a>
<details>
<summary><strong>04 · Cognitive enhancement</strong> — How can I check a conclusion?</summary>

<a href="docs/parts/figures/reasoning-shapes.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/reasoning-shapes-mobile.webp">
    <img src="docs/parts/figures/reasoning-shapes.webp" alt="Can we reach the station by nine? Four ways to examine the same travel plan. Even unanimous answers need a current timetable." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Reasoning Effort](docs/parts/reasoning-effort/README.md#understand) | Spend more time checking a permission change than a spelling fix. | Pack |
| [Reasoning Shapes](docs/parts/reasoning-shapes/README.md#understand) | Use one of four methods to compare plans or challenge a conclusion. | Pack |
| [Recipe Miner](docs/parts/recipe-miner/README.md#understand) | Turn a procedure that keeps working into a draft skill for review. | Pack |
| [Practice Loop](docs/parts/practice-loop/README.md#understand) | Offer a short exercise based on a useful example. The learner can skip it. | Pack |

[Installation and configuration links for this group](docs/parts/README.md#cognitive-enhancement)

</details>

<a name="05--safety-and-governance"></a>
<a name="safety-and-governance"></a>
<details>
<summary><strong>05 · Safety and governance</strong> — When should a command stop for review?</summary>

<a href="docs/parts/figures/guards.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/guards-mobile.webp">
    <img src="docs/parts/figures/guards.webp" alt="When should a command be stopped? The guard checks an action before a connected tool runs it. Verify that the host actually prevents a denied command from running." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Command Guards](docs/parts/guards/README.md#understand) | Flag a risky command before execution when the host calls the hook. | Pack |
| [Review Evaluator · S0–S4](docs/parts/review/README.md#understand) | Choose the depth of review independently of who performed the work. | Included in core |
| [Goals and Goalposts](docs/parts/goalposts/README.md#understand) | Define the evidence needed to finish a task and when to stop retrying. | Included in core |

[Installation and configuration links for this group](docs/parts/README.md#safety-and-governance)

</details>

<a name="06--agent-orchestration"></a>
<a name="agent-orchestration"></a>
<details>
<summary><strong>06 · Agent orchestration</strong> — Who should do the work?</summary>

<a href="docs/parts/figures/execution-router.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/execution-router-mobile.webp">
    <img src="docs/parts/figures/execution-router.webp" alt="Who should handle this task? The router recommends a path. The host checks whether it is available. Check the actual route. A recommendation does not start a worker." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Orchestration Core](docs/parts/orchestration-core/README.md#understand) | Apply the same project rules and capability checks across connected clients. | Full kit |
| [Execution Router · T0–T4](docs/parts/execution-router/README.md#understand) | Decide whether a task needs direct tools, an agent or coordinated workers. | Included in core |
| [Prime + OMP](docs/parts/prime-omp/README.md#understand) | Specify what a worker may propose and which changes require host approval. | Contract only |
| [Execution Providers](docs/parts/execution-providers/README.md#understand) | Qualify a provider and check for an existing job before retrying a launch. | Pack |
| [Profile Manager](docs/parts/profile-manager/README.md#understand) | Switch roles and tool rules, then restore the previous profile. | Pack |

[Installation and configuration links for this group](docs/parts/README.md#agent-orchestration)

</details>

<a name="performance-tools"></a>
<a name="07--performance-and-scaling"></a>
<a name="performance-and-scaling"></a>
<details>
<summary><strong>07 · Performance and scaling</strong> — What would this edit change?</summary>

<a href="docs/parts/figures/change-preview.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/change-preview-mobile.webp">
    <img src="docs/parts/figures/change-preview.webp" alt="Exactly what would change? The request names note.txt and the version that was reviewed. If the file changed or the match is ambiguous, stop and request a fresh preview." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Execution Efficiency](docs/parts/execution-efficiency/README.md#understand) | Reserve room for instructions, evidence and an answer before adding notes. | Pack |
| [Verified Execution](docs/parts/verified-execution/README.md#understand) | Check a draft against required and forbidden text before writing it. | Pack |
| [Performance Runtime](docs/parts/performance-runtime/README.md#understand) | Reuse a checker while its inputs match. Stop it if the rules change or it stalls. | Pack |
| [Execution Inspector](docs/parts/execution-inspector/README.md#understand) | Compare local timelines to see which steps caused delays or retries. | Pack |
| [Change Preview](docs/parts/change-preview/README.md#understand) | Show the exact replacement and flag a file that changed after review. | Pack |
| [Project Review](docs/parts/project-review/README.md#understand) | Ask for a decision, keep a backup and refuse an undo that would erase later work. | Pack |
| [Token and Compute Controls](docs/parts/token-compute/README.md#understand) | Set request budgets and track resource use across adapters. | Full kit |
| [Adaptive Parallelism](docs/parts/parallel/README.md#understand) | Split independent work into bounded jobs and collect the results in one place. | Full kit |
| [Orca Workers](docs/parts/orca/README.md#understand) | Run independent coding jobs with separate workspaces and checks on a qualified host. | Full kit + host |
| [Herdr Review Host](docs/parts/herdr/README.md#understand) | Host isolated reviewers while the parent evaluator keeps the final decision. | External host |
| [Worker Identity and Reconnect](docs/parts/worker-transport/README.md#understand) | Reconnect to the right job and worktree without replaying completed events. | Pack |

[Installation and configuration links for this group](docs/parts/README.md#performance-and-scaling)

</details>

<a name="08--infrastructure-and-automation"></a>
<a name="infrastructure-and-automation"></a>
<details>
<summary><strong>08 · Infrastructure and automation</strong> — What happens when a service goes offline?</summary>

<a href="docs/parts/figures/live-operations.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/live-operations-mobile.webp">
    <img src="docs/parts/figures/live-operations.webp" alt="A first failure schedules another check. A second failure raises one alert. A successful check closes the incident." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Messaging Bridge](docs/parts/messaging/README.md#understand) | Connect a chat service to an agent endpoint you already run. | Pack |
| [n8n Workflows](docs/parts/n8n/README.md#understand) | Check access to your server and schedule a draft for review. | Templates |
| [Machine Roles](docs/parts/topology/README.md#understand) | Choose which machine stores data, runs jobs or acts as a gateway. | Pack |
| [Live Operations](docs/parts/live-operations/README.md#understand) | Retry a failed connection, raise one alert and report recovery. | Pack |
| [Project Extensions](docs/parts/project-extensions/README.md#understand) | Check a project for missing comic pages, broken Ren’Py jumps or invalid JSON. | Pack |
| [Verified Maintenance](docs/parts/maintenance/README.md#understand) | Require a successful backup and a human review for scheduled changes. | Pack |

[Installation and configuration links for this group](docs/parts/README.md#infrastructure-and-automation)

</details>

<a name="09--adaptive-communication"></a>
<a name="adaptive-communication"></a>
<details>
<summary><strong>09 · Adaptive communication</strong> — How should the same facts sound in different replies?</summary>

<a href="docs/parts/figures/adaptive-communication.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/adaptive-communication-mobile.webp">
    <img src="docs/parts/figures/adaptive-communication.webp" alt="One incident, three useful replies A spreadsheet import stopped because its header row is missing. The wording changes with the question. The facts stay the same." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Adaptive Communication Layer](docs/parts/adaptive-communication/README.md#understand) | Choose a reply style for each request using shared preferences. | Pack |
| [Learning Hooks](docs/parts/learning-hooks/README.md#understand) | Offer a short lesson after an eligible reply while leaving code and data intact. | Pack |
| [Reply Register Router](docs/parts/reply-register/README.md#understand) | Pick a short answer, explanation, procedure, document or editing style. | Included · selectable |
| [Caveman](docs/parts/caveman/README.md#understand) | Shorten a reply at one of three settings while keeping warnings intact. | Included · selectable |
| [Humanizer](docs/parts/humanizer/README.md#understand) | Make prose sound natural without changing facts or confidence. | Included · selectable |
| [Writing Standard](docs/parts/writing-standard/README.md#understand) | Apply technical writing conventions and optionally check them with a linter. | Included · selectable |

<a name="adaptive-communication-components"></a>
The Adaptive Communication Layer includes the Reply Register Router, Caveman, Humanizer and Writing Standard. You can also select them separately.

[Installation and configuration links for this group](docs/parts/README.md#adaptive-communication)

</details>

<a name="shared--harness-interoperability"></a>
<a name="harness-interoperability"></a>
<details>
<summary><strong>Shared · Harness interoperability</strong> — How do I know my client is connected?</summary>

<a href="docs/parts/figures/adapters.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="docs/parts/figures/adapters-mobile.webp">
    <img src="docs/parts/figures/adapters.webp" alt="Is your assistant connected yet? A reference adapter is the starting point for a working connection. A downloaded adapter alone cannot confirm that a live hook ran." width="100%">
  </picture>
</a>

| Part | What it helps you do | Delivery |
|---|---|---|
| [Installer and Rollback](docs/parts/installer/README.md#understand) | Preview an installation, verify managed files and restore an earlier version. | Full kit |
| [Orchestration Protocol](docs/parts/protocol/README.md#understand) | Give clients and the core a shared format for requests and results. | Full kit |
| [Adapter SDK](docs/parts/adapter-sdk/README.md#understand) | Translate a new client’s events and declare which features it supports. | Full kit |
| [Harness Adapters](docs/parts/adapters/README.md#understand) | Connect a supported client to the core using the client’s native events. | Full kit + host |
| [Adapter Conformance Tests](docs/parts/conformance/README.md#understand) | Test a client’s protocol behavior offline before trying a live connection. | Full kit |

[Installation and configuration links for this group](docs/parts/README.md#harness-interoperability)

</details>

## Configuration and removal

[Manage pack settings](docs/PACK-CONTROLS.md) · [Undo project changes](docs/UNIVERSAL-INSTALL.md#change-your-mind) · [Remove a managed installation](docs/UPDATE-AND-REMOVE.md)

## Advanced documentation

<details>
<summary>Original orchestration diagram · routing, review and optional workers</summary>

This earlier design shows how Prime, OMP and human review can fit together. Check [current client support](COMPATIBILITY.md) before planning a live setup.

<a href="assets/harness-fusion-hierarchy.webp">
  <img src="assets/harness-fusion-hierarchy.webp" alt="The original design connects clients to a shared core, then separates execution, review and final verification." width="100%">
</a>

</details>

[Architecture](docs/ARCHITECTURE.md) · [Documentation](docs/README.md) · [Research and limitations](docs/EVIDENCE.md) · [Compatibility](COMPATIBILITY.md) · [Attribution](ATTRIBUTION.md)

StarLotus is distributed under [GNU GPL version 3](LICENSE). See the [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md). Maintainers should read [AGENTS.md](AGENTS.md) and the Git-only file `KIT-MAINTENANCE.md`.
