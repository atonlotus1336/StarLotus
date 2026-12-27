# Pi adapter

**Harness Adapters** · [Understand](../../../docs/parts/adapters/README.md#understand) · [Install](../../../docs/parts/adapters/README.md#install) · [Configure](../../../docs/parts/adapters/README.md#configure)

<a href="../../../docs/parts/figures/client-pi.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../../docs/parts/figures/client-pi-mobile.webp">
    <img src="../../../docs/parts/figures/client-pi.webp" alt="What crosses the Pi extension boundary? A Pi event includes data and the current session. Verify the session is unchanged before testing another event." width="100%">
  </picture>
</a>

This adapter maps Pi extension events to the universal orchestration protocol.
It evolves the earlier request-projection extension: tool selection,
token-compute optimization, routing, authority, memory, retrieval, and provider
policy are shared-core operations rather than Pi-local policy.

The extension supplies a closed event with `event`, `operation`, `data`, and a
closed `session` object. Responses retain provider accounting and context
attribution. Source qualification does not modify Pi extensions, settings,
providers, models, tools, or live sessions.

Provider-free qualification:

```text
python modules/conformance-kit/run-conformance.py --harness-dir modules/adapters/pi
python modules/adapters/verify-adapters.py
```
