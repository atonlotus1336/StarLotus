# Codex adapter

**Harness Adapters** · [Understand](../../../docs/parts/adapters/README.md#understand) · [Install](../../../docs/parts/adapters/README.md#install) · [Configure](../../../docs/parts/adapters/README.md#configure)

<a href="../../../docs/parts/figures/client-codex.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../../docs/parts/figures/client-codex-mobile.webp">
    <img src="../../../docs/parts/figures/client-codex.webp" alt="What does a Codex notification prove? An event describes activity in a thread or turn. Seeing a tool event does not prove that the core authorized that action." width="100%">
  </picture>
</a>

This adapter translates Codex thread, turn, item, tool, and lifecycle
notifications into the universal orchestration protocol. Native Codex events are
transport signals, not proof that the SDK authorized a native action.

The predecessor's server-owned mediation and honest native-bypass labeling are
preserved as contract intent. Routing, authority, capability discovery, memory,
retrieval, token-compute optimization, and provider accounting stay in the
shared core. Source qualification does not change Codex configuration or run a
model request.

```text
python modules/conformance-kit/run-conformance.py --harness-dir modules/adapters/codex
```
