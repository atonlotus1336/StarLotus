# Fake harness

**Adapter Conformance Tests** · [Understand](../../../docs/parts/conformance/README.md#understand) · [Install](../../../docs/parts/conformance/README.md#install) · [Configure](../../../docs/parts/conformance/README.md#configure)

<a href="../../../docs/parts/figures/fake-client.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../../docs/parts/figures/fake-client-mobile.webp">
    <img src="../../../docs/parts/figures/fake-client.webp" alt="Can we test a client without a model? A fake client sends a known request and checks the round trip. Change a required field and confirm the test catches the mismatch." width="100%">
  </picture>
</a>

This provider-free harness proves that a previously unknown client can connect
with one manifest and one translation-only adapter. Its local event keys are
`op`, `body`, `conversation`, and `state`; its local responses preserve payload,
provider accounting, context attribution, and structured errors.

It has no network client, provider configuration, credential value, runtime
service, or private machine dependency.
