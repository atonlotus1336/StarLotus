<a name="try-one-upgrade"></a>

# Try an example or export a portable ZIP

**Installing into a project?** Choose [Recommended, Custom or Full](docs/UNIVERSAL-INSTALL.md). This page is for trying examples and making standalone archives. Exporting a ZIP leaves your project unchanged.

StarLotus is licensed under GNU GPL version 3. Read the [license](LICENSE) and [third-party notices](THIRD-PARTY-NOTICES.md). The [catalog](docs/parts/README.md) shows which capabilities are available as files and which require a host.

## Start without a terminal

Open the extracted kit folder. Open `docs`, then `parts`, then `examples`. Choose one of these Markdown files and open it in a text editor. Copy the example into a test conversation or point your agent at the file.

| File | What to try |
|---|---|
| [constitution.md](docs/parts/examples/constitution.md) | Give the agent conflicting evidence during a read-only task. |
| [master-index.md](docs/parts/examples/master-index.md) | Ask it to pick a skill, then try an unrelated task. |
| [icm.md](docs/parts/examples/icm.md) | Follow one stage in a sample release review. |
| [marm.md](docs/parts/examples/marm.md) | Match five questions to sources on paper. |

## Select a pack on Windows

From the desktop, open File Explorer. Open the extracted folder that contains `README.md` and `installer`. Click the address bar, type `powershell` and press Enter. Use Python 3.11 or newer.

[PowerShell] List all options, then preview Foundation.

```powershell
python -B installer/parts.py --list
python -B installer/parts.py --profile foundation
```

[PowerShell] Create one new ZIP of the selected parts. Use an unused filename.

```powershell
python -B installer/parts.py --profile foundation --output ../foundation.zip --apply --yes
```

## Select a pack on Linux or macOS

Open the extracted kit folder in your file manager. Open a terminal in that folder. Use Python 3.11 or newer.

[bash] Preview two choices, then save them together.

```bash
python3 -B installer/parts.py constitution guards
python3 -B installer/parts.py constitution guards --output ../my-parts.zip --apply --yes
```

## Use your selection

Open the new ZIP in the parent folder, extract it, then open `starlotus-parts/START.md`. Review the included files. Attach `STARLOTUS.md` as project instructions. Each selected rule starts in Auto. [Change modes or disable a rule](docs/PACK-CONTROLS.md). For hooks and services, follow the selected component guide and test in a disposable workspace. Creating an archive does not register hooks, edit your settings, activate providers or overwrite an archive.

## Profile contents

These shortcuts work with [Custom installs](docs/UNIVERSAL-INSTALL.md#advanced-profiles) and portable archives.

| Profile | Includes |
|---|---|
| foundation | Constitution, Methodology Charter, Master Index template |
| context | ICM workspace pilot and Retrieval Playbook |
| memory | MemoryWeaver and a startup digest hook |
| reasoning | Reasoning Effort and four reasoning methods |
| safety | Constitution and Command Guards |
| learning | Recipe Miner and Practice Loop |
| communication | Reply Register Router, Caveman, Humanizer and Writing Standard |
| performance | Execution Efficiency, Verified Execution, Change Preview and Project Review |
| explore | The four introductory examples plus the Constitution guide |

For [Adaptive Communication](modules/adaptive-communication/README.md), use the same pack command above with `--profile communication`. Auto is the default. With the kit SDK, use the returned reply hint on the first turn. For standalone use, follow the guide to connect your host.

Combine a profile with individual IDs. The selector includes required files once. For example, choosing `memory-digest` brings MemoryWeaver with it. Choosing `marm` includes a local search tool and example records. Unsupported standalone requests stop with a link to the relevant card. For the full SDK use [the existing setup and rollback workflow](docs/QUICK-START.md).

## Installing alongside an earlier kit

Choose a new folder for StarLotus and a separate empty directory for its data. Keep your earlier installation and its backups intact. The installer does not migrate existing data, environment variables, custom adapters or rollback records from a differently named kit.

1. Follow the [quick start](docs/QUICK-START.md) in the newly extracted StarLotus folder. Replace the example paths with unused locations.
2. Verify a disposable project before connecting any live host. A full bundle extracts into `StarLotus/`. A selection extracts into `starlotus-parts/`.
3. For custom integrations, use the supplied `starlotus_adapter`, `starlotus_core` and `starlotus_token_compute` packages. Use the current manifests for settings and protocol identifiers. Recreate local bindings with the new names.
4. If you use reply routing, review your preferences. The default location is `~/.starlotus/reply.json`. Set `STARLOTUS_REPLY_REGISTRY` to a dedicated absolute path to share settings across clients.

Keep the old data separate until you have verified a supported import or restored a test copy. Never mix rollback snapshots from separate installations.
