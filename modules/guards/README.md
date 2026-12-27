# Command Guards — advisory command review

**Command Guards** · [Understand](../../docs/parts/guards/README.md#understand) · [Install](../../docs/parts/guards/README.md#install) · [Configure](../../docs/parts/guards/README.md#configure)

Patterns can miss destructive operations. A clear result gives no assurance
that a command is safe. Use least privilege, isolated workspaces and backups.
Only a host that intercepts the operation and honors the decision can block it.
Hermes MCP registration alone provides no enforcement.

<a href="../../docs/parts/figures/guards.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/guards-mobile.webp">
    <img src="../../docs/parts/figures/guards.webp" alt="When should a command be stopped? The guard checks an action before a connected tool runs it. Verify that the host actually prevents a denied command from running." width="100%">
  </picture>
</a>

The Python hook compares command text and supplied arguments with a policy.
It can request review or return a denial for configured patterns. It cannot
predict the effects of arbitrary programs.

The hook accepts a command string or a host-supplied argument list in `tool_input.argv`.
Use one representation. The hook checks recursive removal operands separately and
asks for review on malformed input. Policy patterns still apply. POSIX tokenization
is only an additional check on text. It cannot predict shell expansion, aliases,
PowerShell evaluation, links or the contents of scripts. Silence means no match.
Keep native restrictions enabled and confirm with a disposable example that
the host actually stops an action when the hook requests approval.

## The three files

- `destructive-patterns.json` — the policy. 19 ready-made rules plus an example
  showing how to add your own "never again" rules (each cites the incident behind it).
- `dry-run-gate.py` reads host events and checks supported operations.
  It stays silent when no pattern matches.
- `test-dry-run-gate.py` defines the scope of the proof. 67 cases cover
  named triggers, benign examples and protected write targets. Additional
  tests in the checkout cover `find -delete`, inline Python directory removal,
  `shred` and `mv` in both text and argument lists.

## Install just this part (Claude Code, ~2 minutes)

1. Copy this folder anywhere (e.g. `~/.claude/guards/`).
2. Run the policy self-test.
   ```bash
   python test-dry-run-gate.py
   ```
3. Register the hook in your `~/.claude/settings.json`:
   ```json
   "hooks": {"PreToolUse": [{"matcher": "Bash|PowerShell|Write|Edit|MultiEdit|NotebookEdit",
     "hooks": [{"type": "command", "command": "python /path/to/dry-run-gate.py", "timeout": 10}]}]}
   ```
4. Test the analyzer with a simulated tool event. The input below is JSON
   data. No removal operation runs. Expect an `ask` decision.

   [bash]

       printf '%s\n' '{"tool_name":"Bash","tool_input":{"argv":["find","sample","-delete"]}}' | python dry-run-gate.py

5. Test host enforcement separately on disposable data. Keep the hook
   disabled for any workflow where you cannot confirm how the host handles
   its decisions.

Customize the example patterns to match your protected paths and rerun the
self-test. Other hosts need their own supported pre-action integration.
