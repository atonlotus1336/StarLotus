# Thin adapter templates

**Adapter SDK** · [Understand](../../../docs/parts/adapter-sdk/README.md#understand) · [Install](../../../docs/parts/adapter-sdk/README.md#install) · [Configure](../../../docs/parts/adapter-sdk/README.md#configure)

<a href="../../../docs/parts/figures/new-adapter.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../../docs/parts/figures/new-adapter-mobile.webp">
    <img src="../../../docs/parts/figures/new-adapter.webp" alt="What belongs in a new adapter? Copy the thin adapter templates and give your client a unique identity. Run conformance tests before connecting the adapter to a real account." width="100%">
  </picture>
</a>

Copy both files into a new adapter package. Change harness identity and local
translation code only. Shared routing, authority, retrieval, memory, provider,
activation, and optimization logic must remain in `orchestration-core`.

The manifest stores credential references, never credential values. Keep local
configuration outside the repository and pass its reference to the installer.
