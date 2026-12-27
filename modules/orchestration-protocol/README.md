# Universal orchestration protocol

**Orchestration Protocol** · [Understand](../../docs/parts/protocol/README.md#understand) · [Install](../../docs/parts/protocol/README.md#install) · [Configure](../../docs/parts/protocol/README.md#configure)

<a href="../../docs/parts/figures/protocol.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/protocol-mobile.webp">
    <img src="../../docs/parts/figures/protocol.webp" alt="Two chats ask “Is it ready?” The same words can refer to two different jobs. Carry the session and message ID through the full exchange." width="100%">
  </picture>
</a>

**What it is:** the versioned language spoken between the StarLotus shared core and
any Hermes, OpenCode, Pi, Antigravity, Codex, Claude Code, MOA, or future adapter.

**Why you would want it:** a new harness implements one translation layer instead
of rebuilding routing, safety, tools, skills, memory, retrieval, and token policy.

## Install only this part

Copy this directory beside the kit's `installer` package. Keep the operation
catalog and envelope schema together. They share the same protocol version.
No provider, service, model, or credential is configured by this module.

## Test it worked

Run:

```bash
python verify-protocol.py --selftest
```

The command validates the schema, operation coverage, ownership boundary,
credential-reference rule, fixtures, and fail-closed negative cases without a
provider call.

Read [SPEC.md](SPEC.md) before authoring an adapter.
