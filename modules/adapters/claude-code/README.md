# Claude Code adapter

**Harness Adapters** · [Understand](../../../docs/parts/adapters/README.md#understand) · [Install](../../../docs/parts/adapters/README.md#install) · [Configure](../../../docs/parts/adapters/README.md#configure)

This adapter maps Claude Code hook events to the universal orchestration
protocol. Hook events remain harness-local transport and lifecycle signals;
authority and approvals are decided by the shared core.

The adapter does not contain routing, safety, memory, retrieval, discovery,
token-compute, provider, or evaluation policy. Source qualification does not
install a hook, edit Claude settings, authenticate, or invoke a model.

```text
python modules/conformance-kit/run-conformance.py --harness-dir modules/adapters/claude-code
```
