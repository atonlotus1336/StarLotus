# StarLotus

## Install with your agent

Paste the GitHub repository link alongside this request.

> Install StarLotus from the linked repository for my current project. Follow docs/UNIVERSAL-INSTALL.md, preview all compatible packs, preserve my settings, apply the approved changes and verify the result.

**Want less?** Replace "all compatible packs" with "only the reasoning profile" or "only constitution and icm". [Universal installer and controls](docs/UNIVERSAL-INSTALL.md) | [Browse 39 parts](docs/parts/README.md)

From a separate trusted checkout with Python 3.11+, preview your choice. Substitute your actual project path.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --all

Review the output, then repeat with `--apply --yes`. Reopen the project to load its instructions. Hooks, accounts and services still need their own setup.

StarLotus is a collection of parts for AI assistants. Use a single guide in a chat, assemble a pack for your project or connect several coding clients to the same rules for work and review.

[All 39 parts](docs/parts/README.md) · [How the parts work together](docs/ARCHITECTURE.md) · [Get started](GETTING-STARTED.md) · [Compatibility](COMPATIBILITY.md) · [Attribution](ATTRIBUTION.md)

> **Open source under GNU GPL version 3.** You may use StarLotus commercially, modify it, and redistribute it under the terms of the license. Read the [license](LICENSE), [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md).

**First StarLotus installation?** Choose new program and data directories. StarLotus uses its own package names, settings and connection records. See [the setup guide](GETTING-STARTED.md#installing-alongside-an-earlier-kit) before bringing over an existing project.

**Packs start in Auto when connected.** [Control each pack](docs/PACK-CONTROLS.md) across hosts or for one harness. Choose **Auto**, **On**, **Watch** or **Off**. For a standalone ZIP, attach the included `STARLOTUS.md` as project instructions. Services and enforcement hooks need their own connections.

## What do you want to improve?

| I want my agent to… | Start here | What you get | Setup |
|---|---|---| --- |
| Resolve conflicting instructions | [Constitution](docs/parts/constitution/README.md) | A written policy and a test case | Guide · chat |
| Find the right skill | [Master Index](docs/parts/master-index/README.md) | An editable lookup table | Template · text editor |
| Focus on one project stage | [ICM Workspace](docs/parts/icm/README.md) | A sample folder-based workflow | Pilot · sample files |
| Find evidence for different questions | [MARM Retrieval](docs/parts/marm/README.md) | A five-route paper exercise | Exercise · read only |
| Remember decisions across sessions | [MemoryWeaver](docs/parts/memoryweaver/README.md) | Python software for a local memory store | Pack · Python and a data folder |
| Check a command before it runs | [Command Guards](docs/parts/guards/README.md) | A Python gate for compatible clients | Pack · pre-action hook |
| Compare several possible answers | [Reasoning Shapes](docs/parts/reasoning-shapes/README.md) | Four written methods | Pack · chat |
| Choose the right reply style | [Adaptive Communication](docs/parts/adaptive-communication/README.md) | Reply guidance for a connected client, including [technical writing](docs/parts/writing-standard/README.md) | Pack · Python and a host hook |
| Coordinate coding work | [Execution Router · T0–T4](docs/parts/execution-router/README.md) | Choose direct tools, an agent or coordinated work | Full kit · core |
| Decide how much checking a change needs | [Review Evaluator · S0–S4](docs/parts/review/README.md) | Independent risk and evidence checks in the core | Full kit · core |
| Know when a long task is finished | [Goals and Goalposts](docs/parts/goalposts/README.md) | An agreed endpoint and a record of remaining work | Full kit · core |
| Control resource usage | [Token and Compute Controls](docs/parts/token-compute/README.md) | An optional full-kit integration | Full kit · usage reporting |
| Automate a workflow | [n8n](docs/parts/n8n/README.md) | Templates for your own instance | Templates · own n8n instance |

Only **Full kit** rows above require the shared installation. The other rows are selectable files. Some still need software or a host connection.

[Browse every part by category](docs/parts/README.md) · [Compare execution and review](docs/ARCHITECTURE.md#read-the-decision-before-trusting-the-outcome)

## See one change without installing anything

A release note says “The import tool accepts CSV and PDF.” Only CSV has been verified. Ask an assistant to review that sentence without editing it.

1. Open the [sample workspace](docs/parts/examples/icm-demo/START.md) and follow the review link.
2. If your chat cannot read files, paste the review instructions and draft into it. Compare the draft against the single verified fact. Which part needs evidence?
3. A useful response flags PDF as unverified, suggests “The import tool accepts CSV” and leaves the file alone.

[ICM](docs/parts/icm/README.md) limits what the reviewer reads. The [Constitution](docs/parts/constitution/README.md) explains why a suggestion stays separate from permission to edit. [Follow the same project through a coding change](docs/ARCHITECTURE.md) to see when workers and reviewers become useful.

## Start with one part

Read the [Constitution example](docs/parts/examples/constitution.md) in any chat client. No setup is required for that exercise.

For a portable file pack, open the extracted kit folder in a terminal. Use Python 3.11 or newer. [Step-by-step instructions](GETTING-STARTED.md) include the eight profiles, Windows setup and individual selections.

[PowerShell] Preview the four introductory examples. The second command creates a new archive in the parent folder.

```powershell
python -B installer/parts.py --profile explore
python -B installer/parts.py --profile explore --output ../explore.zip --apply --yes
```

Open `starlotus-parts/START.md` inside the selection. Review each file before linking it to your agent. The [catalog](docs/parts/README.md) explains **39 capabilities**. You can select **24** as file packs. These include examples, templates and contracts. The selector leaves host settings and services untouched. Core features such as S0–S4 share the full installation. External services need separate setup.

## Connect a client

For the complete managed installation, follow the [full quick start](docs/QUICK-START.md). Start on one PC, keep personal data outside the installation and connect only the clients and services you need. See [upgrade and removal](docs/UPDATE-AND-REMOVE.md).

| Interface | How it fits |
|---|---|
| Written instructions | Any client that reads prompts or project files can try the guides. |
| Hooks and services | The host supplies the relevant event, permissions or endpoint. |
| Harness adapters | Eight [reference adapters](modules/adapters/README.md) translate native events into the [protocol](modules/orchestration-protocol/README.md). |
| Shared core | The [core](modules/orchestration-core/README.md) selects how to execute work and how to review it. The host verifies live capabilities. |

![Harnesses connect to a common authority, execution and review layer](assets/harness-fusion-hierarchy.png)

[PowerShell] Check Command Guards with its own 67 tests before connecting it. In its self-test, 67 cases exercise the included policy. Test enforcement separately on your host.

```powershell
python -B modules/guards/test-dry-run-gate.py
```

## What stays separate

- The maintainer snapshot stays in the private source repository. The public distribution and recipient ZIP exclude it. Install your own runtimes and configure access locally.
- The portable [Prime + OMP contract](modules/prime-omp/README.md) requires a separate live bridge. Parallel workers and reviewer processes require host qualification.
- [MARM](docs/superpowers/specs/2026-09-20-marm-v3-kit-design.md) is a proposed retrieval upgrade. The selector includes a demonstration only.
- Review the [release sequence](docs/parts/ROADMAP.md) to see how the next packages fit together.

Maintainers should read [AGENTS.md](AGENTS.md) and the Git-only file `KIT-MAINTENANCE.md` before changing the distribution.
