# Install StarLotus in your project

Start with [Essentials](LOCAL-INTEGRATIONS.md) for local search and command guard checks. You can use these tools without choosing a level. Continue below for optional project guidance.
For a managed installation use [connect with an explicit host configuration](LOCAL-INTEGRATIONS.md#connect-an-installed-copy).
The instruction and descriptor setup below leaves host activation to you.

Choose one setup, preview it, then apply and verify that same selection. All three choices use `installer/integrate.py` from one StarLotus download.

| Setup | Choose it when… | Preview |
|---|---|---|
| **Experimental** | You want a task-specific guidance preset. | [Choose one level](#experimental) |
| **Custom** | You want specific features such as retrieval or shorter replies. | [Select individual packs](#custom) |
| **Full** | You want all 37 selectable packs and the managed core. | [Preview the full install](#full) |

A **level** suggests a combination of packs. A [catalogue category](parts/README.md) helps you find a feature. For example, a small edit can use Level 2, or you can choose Custom and install only the Caveman pack for shorter replies. Both use the same installer.

## Give this to a coding agent

Open the project in your coding client. Start a chat, provide the repository link and paste the request below. Replace **Experimental Level 2** with your choice, such as **Custom with only constitution and icm** or **Full**.

> Set up StarLotus in my current project. My choice is Experimental Level 2. Follow docs/UNIVERSAL-INSTALL.md from a separate trusted checkout. Preview only my selection. Show the project path, packs, core, clients and files that would change. Stop if the selection is unclear or blocked. Wait for my approval before writing. Then apply that exact choice, verify it and explain any manual steps. Preserve my settings and leave credentials and external services alone.

The agent needs file and terminal access. If you only have chat, [try a written example](../GETTING-STARTED.md#start-without-a-terminal).

## Run it yourself

1. From your desktop, open a browser and go to the StarLotus repository on GitHub. Choose **Code → Download ZIP**. Extract it outside the existing project you want to improve. A trusted checkout also works.
2. On Windows, open File Explorer and open the extracted folder containing `installer`. Type `powershell` in the address bar and press Enter. On Linux or macOS, open a terminal in the same folder and use `python3` if needed.
3. Use Python 3.11 or newer. Replace `"../my-project"` in every command with your quoted project path. Setup requires no provider key, package manager or paid model.
4. Pick **one** preview below. The installer detects clients unless you specify a target. Check [where guidance goes](#what-the-host-reads) before approving changes.

<a name="recommended"></a>

### Experimental

Experimental presets group instructions by task. Their effect on accuracy is unproven.

[Choose by task](LOCAL-MODELS.md#compare-the-five-levels). Copy just its preview command. Each level includes the earlier packs. For example, [Level 2](LOCAL-MODELS.md#level-2) includes five packs for checking a small edit. The level commands use the generic client for manual attachment. Follow the client instructions on that page if you already have a project setup.

After the preview, [apply and verify](#apply-and-verify).

### Custom

Browse the [module catalogue](parts/README.md) by need. Check the **Install** link to see whether a part is selectable. To look up IDs, run `python -B installer/parts.py --list` in the same terminal. Use one `--part` per ID. This example selects Constitution and ICM Workspace.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part constitution --part icm

The installer includes required files automatically. For example, selecting `memory-digest` brings MemoryWeaver. Existing projects keep earlier selections unless you use `--only`. Preview any replacement carefully. For grouped selections see [advanced profiles](#advanced-profiles).

After the preview, [apply and verify](#apply-and-verify).

### Full

Use this when you need the shared core as well as all 37 selectable packs. Full includes the SDK and reference adapters. You still configure external services, permissions and live connections separately. For an earlier kit, [keep the installations separate](../GETTING-STARTED.md#installing-alongside-an-earlier-kit).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --all

## Apply and verify

1. Look for `DRY-RUN`. Check the project path, selected packs, core, clients and destination files. If you see `BLOCKED`, stop and read `next_step`.
2. If the preview matches your choice, repeat the **same command** with `--apply --yes` appended. Keep the same project path and selection.
3. After `PASS`, run this check with just the project path and `--verify`.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --verify

Reopen the project in your client. For generic clients, attach the generated `STARLOTUS.md` as project instructions. Check the guidance in a fresh session below. [Adjust or undo your selection](#change-your-mind) at any time.

## What the host reads

Detection checks command availability and familiar folder names. It never launches an application or reads login data. Check the preview, especially on a machine with multiple clients. To limit the targets, specify `--harness codex` or repeat the flag for multiple hosts. A new explicit host list replaces the previously selected targets. Existing installations otherwise keep their chosen hosts.

| Target | Where the guidance goes |
|---|---|
| Codex, Hermes, Pi, OpenCode, Cursor, Antigravity or explicit `agents` | Project `AGENTS.md`. Codex uses a nonempty existing `AGENTS.override.md` first. |
| Claude Code | Project `CLAUDE.md` |
| MOA or generic | Project `STARLOTUS.md`. Attach it in your client as project instructions. |
| No client identified | Use an existing `AGENTS.md` or create `STARLOTUS.md` for manual attachment. |

Clients sharing an instruction file see the same rules. Check your particular version and project trust settings. Project files can be tracked in Git. Review the diff before sharing. The installer does not commit changes.

**Check a real session.** Reopen the target project in a fresh agent session and ask “What is the StarLotus guidance check and which rules are active?” Compare its answer with `guidance_check` and `guidance` from `--status`. Try a matching request as well. A matching code shows the instructions were accessible. It cannot prove every rule was followed.

The core path installs and verifies the SDK and reference adapters. The project instructions immediately supply guidance to readers. Rules about memory, guards, automation and other tools do not create services or enforce commands. See `separate_runtime` for packs needing additional integration and `other_components` for the other 15 catalog entries. These include core functions, external dependencies and designs. The optional MARM pack includes a local Python tool and example records. To use it from an agent, follow the [connection guide](parts/marm/README.md#configure). See the [catalog](parts/README.md) for each part's actual capability.

## Change your mind

Keep the same command and project. Substitute any row below. For a write, preview first and then append `--apply --yes`.

| Arguments | Effect |
|---|---|
| `--status` | Inspect the current selection and check instruction blocks. |
| `--verify` | Also check installed file hashes and run core checks when installed. |
| `--profile reasoning --mode watch` | Ask the agent to identify matching rules without applying them. |
| `--part icm --mode off` | Omit this rule from the project instructions. |
| `--part icm --mode reset` | Remove the project override. Other modes are Auto and On. |
| `--refresh` | Rebuild instructions from the saved selection and current preferences. |
| `--profile reasoning --remove` | Remove these root selections. A required dependency stays if another part needs it. |
| `--rollback` | Swap the current and previous project selections. |
| `--detach` | Remove managed guidance, retaining unrelated text and private recovery files. |

These modes apply to project guidance. For SDK runtime settings use [Pack controls](PACK-CONTROLS.md). Refresh the project after changing SDK settings. Conflicts use the quietest explicit mode, in order Off, Watch, Auto, On. Profiles can overlap. A change to a shared part affects every profile that uses it.

## Recovery and storage

The installer keeps private files under `~/.starlotus/projects/<project-hash>`. The report gives the pack location and backup path. The project identity uses its absolute path. Detach before moving the project. A failed project write restores already written files. Changes outside the managed block are preserved. A changed block, linked file or broken receipt stops installation. Save your edits before resolving a conflict. Backups contain the original instruction files, so keep them private.

Rollback and detach affect the project selection. They retain downloaded packs, core files, local configuration, reference descriptors and backups. A later full install reuses the existing verified core. Use the [managed lifecycle](UPDATE-AND-REMOVE.md) for core upgrades or removal. After an interrupted run, check the backup and working files before clearing a stale `install.lock`. Never clear a lock while another installer is active.

## Advanced profiles

For a **Custom** install, a profile is a shortcut for a named set of packs. The nine profiles have their own membership. For example, the safety profile includes Constitution and Command Guards. The Safety and governance category also describes review capabilities that depend on the core.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --profile safety

Use `--profile context --profile reasoning` to combine profiles, or mix a profile with individual `--part` IDs. Review the result and [apply and verify](#apply-and-verify). Use `--only --profile communication` only if you intend to replace the previous selection.

The profiles are **foundation**, **context**, **memory**, **reasoning**, **safety**, **learning**, **communication**, **performance** and **explore**. [Compare their contents](../GETTING-STARTED.md#profile-contents) or [export a standalone ZIP](../GETTING-STARTED.md) without editing a project.

## Instructions for a small model

1. Resolve the user's project folder before changing directories. Work from a separate checkout. Find Python 3.11+. Keep the project path quoted.
2. Respect the chosen scope. For Experimental, use the exact pack IDs for the requested level in [the level table](LOCAL-MODELS.md#compare-the-five-levels). For Custom, resolve each requested ID or profile. Use `--all` only for Full. Ask for a missing choice or unknown ID. When only a ZIP is requested, use [the pack selector](../GETTING-STARTED.md).
3. Run a preview. Read its JSON and check the actual destinations, hosts and selection. For `BLOCKED`, stop and report `next_step`. For `DRY-RUN`, show the proposed changes.
4. With approval, repeat the same arguments plus `--apply --yes`. Never run installation commands from the destination project or copy private credentials.
5. After `PASS`, run the command with just the same project and `--verify`. Report the selected parts, changed files, backup, manual steps and verification result. Verify live connections separately.
