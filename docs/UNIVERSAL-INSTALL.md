# Install StarLotus in your project

[Understand the 52 parts](parts/README.md) · [Install](UNIVERSAL-INSTALL.md) · [Configure](PACK-CONTROLS.md) · [Local model sizes](LOCAL-MODELS.md)

Use a trusted checkout or extract the GitHub ZIP. Keep that folder separate from the project you want to improve. Python 3.11 or newer is required. No package manager, paid model or provider key is required for setup.

## Give this to a coding agent

Paste the GitHub repository link alongside this request.

> Install StarLotus from the linked repository in my current project. Follow docs/UNIVERSAL-INSTALL.md. Preview all compatible packs, preserve existing settings, apply my approved selection, verify it and report what still needs setup. Leave external services and credentials alone.

Replace “all compatible packs” with “only the reasoning profile” or “only constitution and icm” for a smaller install. The agent needs terminal and file access. A chat-only model can guide you through the steps.

## Run it yourself

From the Windows desktop, open File Explorer, open the extracted folder containing `installer`, type `powershell` in the address bar and press Enter. On Linux or macOS, open a terminal in that folder and use `python3` if needed. Replace the quoted project path with the existing project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --all

Read the proposed file names, modes and instruction text. Choose **one** scope. The following examples apply the reviewed choice.

| Goal | Arguments to put after the project path |
|---|---|
| All 37 selectable packs plus the managed core | `--all` |
| Context planning, draft checks, previews and interactive review | `--profile performance` |
| One profile | `--profile foundation` |
| Two profiles together | `--profile context --profile reasoning` |
| Individual parts | `--part constitution --part icm` |
| Replace the current selection with one pack | `--only --profile communication` |

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --all --apply --yes
    python -B installer/integrate.py --project "../my-project" --verify

To see every ID and profile, run `python -B installer/parts.py --list`. The profiles are **foundation**, **context**, **memory**, **reasoning**, **safety**, **learning**, **communication**, **performance** and **explore**. A modular install copies only selected packs, their required files, notices and instructions. For instance, memory-digest brings MemoryWeaver. It does not pull in the core. Later selections add to the existing installation unless you specify `--only`.

## Instructions for a small model

1. Resolve the user's project folder before changing directories. Work from a separate checkout. Find Python 3.11+. Keep the actual project path quoted.
2. Translate the request into one scope from the table. Never substitute all for an unknown ID. When only a ZIP is requested, use [the pack selector](../GETTING-STARTED.md).
3. Run the exact preview. Read only its JSON. For `BLOCKED`, stop and report `next_step`. For `DRY-RUN`, check the selection and destinations against the user's request.
4. With authorization for those changes, repeat the same arguments plus `--apply --yes`. Never run installation commands from the destination project or copy private credentials.
5. On `PASS`, run the command with just the same project and `--verify`. Report the selected parts, changed files, backup, manual steps and verification result. Never interpret an installed adapter as a running service.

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
