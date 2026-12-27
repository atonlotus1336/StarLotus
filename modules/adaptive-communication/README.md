# Adaptive Communication Layer

**Adaptive Communication Layer** · [Understand](../../docs/parts/adaptive-communication/README.md#understand) · [Install](../../docs/parts/adaptive-communication/README.md#install) · [Configure](../../docs/parts/adaptive-communication/README.md#configure)

<a href="../../docs/parts/figures/reply-register.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/reply-register-mobile.webp">
    <img src="../../docs/parts/figures/reply-register.webp" alt="Which style wins when two cues match? Consider the request “Write a report with a checklist.” The host receives a writing hint. The task and permissions stay unchanged." width="100%">
  </picture>
</a>

[Reply Register Router](../../docs/parts/reply-register/README.md)

Use one reply policy for several agents. The router reads each user turn and returns one short style instruction. It leaves the user's message, task routing, model choice and tool permissions unchanged.

**Auto starts on the first accepted user message** when this module is installed beside the kit's adapter SDK. No activation command, settings file or provider is required. Existing choices, including Off, take priority. The router does not log prompts.

The SDK returns a style hint. Your host must use it when preparing the reply. A standalone pack can route immediately through the CLI or Python interface. Extracting files does not register hooks in external apps.

## Try it on Windows

From the desktop open File Explorer, extract the ZIP, and open the folder containing `modules`. Click the address bar, enter `powershell` and press Enter. Use Python 3.11 or later.

[PowerShell]

```powershell
$router = 'modules/adaptive-communication/communication.py'
python -B modules/adaptive-communication/verify.py
python -B $router status
'How do I install the plugin?' | python -B $router route --harness codex
```

## Try it on Linux or macOS

From your home folder, extract the ZIP. Open a terminal in the folder containing `modules`.

[bash]

```bash
router=modules/adaptive-communication/communication.py
python3 -B modules/adaptive-communication/verify.py
python3 -B "$router" status
echo "How do I install the plugin?" | python3 -B "$router" route --harness codex
```

On a fresh install, expect Auto for each host and a STRICT instruction for the example procedure. Preferences are read from `~/.starlotus/reply.json` and saved only by `set --apply`. Use `STARLOTUS_REPLY_REGISTRY` to share an absolute path outside the kit across hosts. The CLI option `--registry` takes precedence. Invalid settings suppress hints until repaired. Serialize settings changes on shared storage.

## Pick a style

| Mode | Register | Example request or behavior |
|---|---|---|
| auto | Selected per turn | Match the response to the task. Uncertain cases use Lite. |
| ultra | ultra | Is it done yet? |
| full | terse | Quick update on the build. |
| lite | tight | Investigate the failed test. Use complete sentences without filler. |
| plain | explain | Should we use A or B? |
| steps | procedure | How do I install this? Use the Strict writing rules. |
| doc | document | Draft a project report. Use the Flavored writing rules. |
| humanizer | humanize | Humanize this paragraph. Preserve facts and voice. |
| watch | tight | Return the proposed choice in JSON as `suggested` and send Lite. |
| off | none | No instruction. No judge call. |

A setting for `all` replaces all listed preferences. Apply exceptions afterward. With routing enabled, start one prompt with `/register steps`, `/register doc`, `/register humanize` or `/caveman ultra`. Overrides last one turn and never write preferences. Only the settings command persists changes. The portable router does not change live chat locks.

## Attach to a host

With the standard SDK, read `BridgeResult.reply_hint` after dispatch. The same nonempty hint appears in `local_response["reply_hint"]` for dictionary responses. Apply it once to the current reply's style context. Skip empty hints. Keep it out of the message history and the core request.

For standalone use, choose one integration below. Use a **per-turn** context slot. A host with a user-prompt hook can pass the human message on standard input to `communication.py route --harness HOST --hint-only`. Add nonempty stdout to that turn's style context. Ignore empty output or a command failure. Keep the original input. Do not pass tool output, attachments or system messages as user prompts.

For a custom adapter without the standard bridge, add this directory to the host's Python import path. At the user-message boundary use the following in place of the usual translation call.

```python
from adapter import prepare_reply

turn_context = []
request = prepare_reply(adapter, event, turn_context.append)
# Dispatch the translated request as usual. Supply turn_context to the renderer
# for this response only. Never add undeclared fields to the protocol.
```

The reference adapters are Hermes, Codex, Claude Code, OpenCode, Pi, Cursor, MOA and Antigravity. The CLI IDs are `hermes`, `codex`, `claude-code`, `opencode`, `pi`, `cursor`, `moa` and `antigravity`. The aliases `hermes-os-reference`, `claude` and `pi-coding-agent` also work. DSH uses the `dsh` or `deepseek-harness` key with the standard-input interface. Other clients can use `generic`. A host without a turn hook can use the individual Markdown skills manually.

Auto uses English rules. To use your own classifier, pass a bounded, trusted `judge(text)` callback to `prepare_reply` or `communication.route`. Only register names from the table are accepted. Invalid answers and exceptions fall back to local rules. The host controls timeouts, data sharing and costs. No callback ships enabled.

## Use individual parts

The communication profile combines the router with `caveman/SKILL.md`, `humanizer/SKILL.md` and `../writing-standard/writing-standard.SKILL.md`. Each is also selectable separately. The standalone router supplies concise built-in hints even without the longer guides. Load matching guidance on demand. Keep the full guides out of unrelated prompts.

Strict and Flavored adapt Simplified Technical English principles. They do not certify compliance. Use the optional checker on completed instructions.

[PowerShell]

```powershell
python -B modules/writing-standard/slop-lint.py --strict runbook.md
```

## Disable and remove

From the same folder, run the command below. Replace `all` with one ID to disable a single host. Use the same command with auto in place of off to restore Auto. Omit `--apply` to preview a change. Run status to verify. Unlink the hook and skills before removing files. Keep the shared registry if another installation uses it.

[PowerShell]

```powershell
python -B $router set --harness all --mode off --apply
python -B $router status
```

[bash]

```bash
python3 -B "$router" set --harness all --mode off --apply
python3 -B "$router" status
```
