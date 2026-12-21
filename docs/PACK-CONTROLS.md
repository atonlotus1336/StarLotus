# Turn packs on or off

[Understand the 45 parts](parts/README.md) · [Install](UNIVERSAL-INSTALL.md) · [Configure](PACK-CONTROLS.md)

**Installing into a project?** Use [the universal installer](UNIVERSAL-INSTALL.md) for all compatible packs, a profile or individual parts. It previews project changes and includes rollback.

**Auto is the default as soon as a host connects a pack.** You do not need to save preferences to get started. An archive on disk cannot change another app. Choose one integration path per feature to avoid duplicate instructions.

| Mode | What happens on an eligible event |
|---|---|
| `auto` | Apply the pack when relevant. A connected event hook runs by default. |
| `on` | Include a selected guide every turn or run a registered hook on every eligible event. Style selection still follows the router. |
| `watch` | Report a match without adding guidance or calling the action. |
| `off` | Skip this optional integration. |
| `reset` | Remove the saved override. Fall back to the shared setting, then Auto. |

Modes never grant permission, turn off safety enforcement, change the core protocol, start a provider or authorize a purchase. A template stays a template. Read the [catalog](parts/README.md) to check delivery and prerequisites.

## I downloaded a small ZIP

1. From your desktop, open Downloads, extract the ZIP and open `starlotus-parts`.
2. Read `START.md`. Review `STARLOTUS.md` and keep only the rules you want.
3. In your agent's project settings, attach `STARLOTUS.md` as persistent project instructions. If your app only accepts text, paste its contents there.
4. Start a new chat and try the example in your pack. Change the bracketed mode beside any rule to `[off]`, `[watch]` or `[on]`. Reload the instructions or update the pasted copy after edits.

This is guidance interpreted by your model. For example, the Guards rule prompts a check before deletion. Enforcing a command block requires the actual guard hook. A MemoryWeaver rule needs a configured store to retrieve anything. Removing the instructions detaches the guidance. The commands below control software integrations separately.

## I installed the kit

From the Windows desktop, open File Explorer, open the StarLotus folder containing `installer`, click the address bar, type `powershell` and press Enter. On Linux or macOS, open a terminal in that folder and use `python3` in place of `python`.

[PowerShell or bash]

    python -B installer/parts.py --list
    python -B installer/parts.py --status --harness codex
    python -B installer/parts.py --profile reasoning --mode watch --harness codex --apply --yes
    python -B installer/parts.py --profile reasoning --mode reset --harness codex --apply --yes
    python -B installer/parts.py caveman --mode off --apply --yes
    python -B installer/parts.py caveman --mode reset --apply --yes

Omit `--apply --yes` to preview. Omit `--harness` to change shared defaults. The next integrated event reads your choice. Status shows saved policy and delivery type. It cannot inspect whether a separate app actually loaded the module.

- A harness override wins over the shared setting. An explicit Auto can override a shared Off. Reset removes only the selected scope.
- A profile updates all its members and packaged dependencies. Shared parts have one setting per scope. Changing Constitution in Safety also affects Foundation. Use an individual ID to change only one part.
- `adaptive-communication` and `reply-register` gate the router. Turning off `caveman` silences compression hints while preserving procedures and editing. Saved reply Off still wins. See [reply settings](../modules/adaptive-communication/README.md) for Lite, Full, Ultra, manual styles and the separate reply Watch behavior.
- Settings live in `~/.starlotus/packs.json`. Hosts may share an absolute file path through `STARLOTUS_PACK_SETTINGS`. Keep it outside the kit, use one writer at a time and never store secrets in it. Invalid settings block changes and suppress optional SDK guidance until repaired.

## I maintain an adapter

Use the existing manifest, adapter and core. Pass a trusted function that adds temporary context for this turn. It must finish before the host asks the model to reply.

```python
from starlotus_adapter import UniversalHarnessBridge

bridge = UniversalHarnessBridge(
    manifest=manifest, adapter=adapter, core=core,
    add_context=host.add_turn_context,
)
result = bridge.dispatch(event)
for key in result.watching:
    host.show_status(key)
```

The default bridge selects relevant instructions for Constitution, Methodology, Master Index, ICM, MARM, Retrieval Playbook, Reasoning Effort, Reasoning Shapes, Guards, Execution Efficiency, Verified Execution, Change Preview and Project Review. These are concise prompts. They do not execute tools. Pass `guides={"constitution", "methodology"}` to limit selection or `guides=()` to omit them. Use `communication=False` to omit style routing. Only accepted user messages supply context. If the host already consumes `result.pack_context` and `result.reply_hint`, omit the callback.

For other integrations, wrap the authorized host action at its actual event. This example runs an already configured local digest reader at session start. One binding is enough. No second activation flag is required.

```python
from starlotus_adapter.packs import PackControls

def on_session_start(host):
    controls = PackControls(host.manifest.name)
    controls.run("memory-digest", host.attach_authorized_digest)
    return controls.watching
```

Use a fresh controls object per event. You can pass `relevant=...` for a soft relevance test. Check hard requirements such as authorization, availability and safety before calling `run`. On can override relevance. Never wrap a required safety check in an optional mode. Handle settings errors by skipping the optional action and reporting the problem. Independent services and scripts that do not read these controls retain their own switches.

To verify a connection, use Watch with a matching event, check the reported ID, switch to Auto and confirm one effect. Switch to Off and repeat. With the example above, expect one digest in Auto and none in Watch or Off.
