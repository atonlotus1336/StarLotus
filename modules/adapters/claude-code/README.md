# Claude Code adapter

**Harness Adapters** · [Understand](../../../docs/parts/adapters/README.md#understand) · [Install](../../../docs/parts/adapters/README.md#install) · [Configure](../../../docs/parts/adapters/README.md#configure)

<a href="../../../docs/parts/figures/client-claude-code.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../../docs/parts/figures/client-claude-code-mobile.webp">
    <img src="../../../docs/parts/figures/client-claude-code.webp" alt="Did the Claude Code hook actually run? A translated hook event and a live installation are separate checks. Verify the host sends the event and honors the decision before relying on it." width="100%">
  </picture>
</a>

This adapter maps Claude Code hook events to the universal orchestration
protocol. Hook events remain harness-local transport and lifecycle signals;
authority and approvals are decided by the shared core.

The adapter does not contain routing, safety, memory, retrieval, discovery,
token-compute, provider, or evaluation policy. Source qualification does not
install a hook, edit Claude settings, authenticate, or invoke a model.

```text
python modules/conformance-kit/run-conformance.py --harness-dir modules/adapters/claude-code
```
