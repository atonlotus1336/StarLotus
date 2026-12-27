# Universal harness adapter SDK

**Adapter SDK** · [Understand](../../docs/parts/adapter-sdk/README.md#understand) · [Install](../../docs/parts/adapter-sdk/README.md#install) · [Configure](../../docs/parts/adapter-sdk/README.md#configure)

<a href="../../docs/parts/figures/adapter-sdk.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/adapter-sdk-mobile.webp">
    <img src="../../docs/parts/figures/adapter-sdk.webp" alt="How does a new app join the system? A classroom app has a button called Send question. The app keeps its own buttons. Unsupported actions must be reported." width="100%">
  </picture>
</a>

**What it is:** the small, public boundary between any AI harness and the shared
StarLotus orchestration core.

**Why you would want it:** a harness author declares capabilities in one manifest
and implements six small translation/lifecycle methods. Routing, authority, memory, retrieval,
skills, tools, token optimization, provider policy, activation, and rollback stay
inside the shared core.

## Author a thin adapter

1. Copy `templates/harness-manifest.json` and `templates/adapter.py`.
2. Change only portable identity, capability, operation, and entry-point fields.
3. Keep credential values in the recipient's environment or secret store; the
   manifest contains references only.
4. Run `python verify-adapter-sdk.py --selftest`.

Adapters translate local events into `AdapterRequest` values and core responses
back into the harness format. They must not implement shared policy or modify
`core-policy.json`.

## Provider-free verification

```bash
python verify-adapter-sdk.py --selftest
```

The verifier negotiates a fake harness, sends requests through the real shared
core, checks portability mutations, and asserts zero provider calls.

## Adaptive replies

Install [Adaptive Communication](../adaptive-communication/README.md) alongside this SDK to start in Auto. On an accepted user message, use the nonempty `BridgeResult.reply_hint` once as style guidance for the current response. A dictionary response also includes that hint under `reply_hint`. No extra activation step is required. Omitted modules and explicit Off produce no hint. Existing user choices take precedence.

## Optional integrations

[Connect pack controls](../../docs/PACK-CONTROLS.md) to apply guidance on accepted user turns or run a registered action at its host event. Use Auto, On, Watch or Off without changing the core envelope.
