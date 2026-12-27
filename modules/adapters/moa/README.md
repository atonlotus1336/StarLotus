# MOA adapter

**Harness Adapters** · [Understand](../../../docs/parts/adapters/README.md#understand) · [Install](../../../docs/parts/adapters/README.md#install) · [Configure](../../../docs/parts/adapters/README.md#configure)

<a href="../../../docs/parts/figures/client-moa.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../../docs/parts/figures/client-moa-mobile.webp">
    <img src="../../../docs/parts/figures/client-moa.webp" alt="Which stage produced this answer? Keep the stage of each MOA event visible through translation. The adapter carries stage events. The host supplies the models and runs the process." width="100%">
  </picture>
</a>

This adapter translates MOA proposal, critique, aggregation, and lifecycle
events into the universal orchestration protocol. It does not copy the Hermes
MOA loop, aggregator, trace store, model-slot selection, or cost policy.

Prime routing, authority, capability discovery, context selection,
token-compute optimization, provider/model policy, and call accounting remain
shared-core responsibilities. Source qualification does not enable MOA mode or
make a provider request.

```text
python modules/conformance-kit/run-conformance.py --harness-dir modules/adapters/moa
```
