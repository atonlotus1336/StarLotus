# Orchestration Core

[All parts](../README.md) · Agent orchestration · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Share execution decisions across several clients

**What it is**

The Orchestration Core is the library that applies shared rules for authority, available capabilities and execution to requests from connected clients. It gives those clients one place to evaluate what a task may do.

**How it upgrades your harness**

When you switch interfaces, the same policy can govern a request even if each app exposes different tools. A client needs a working adapter and accurate capability declarations for this protection to apply.

<a href="../figures/orchestration-core.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/orchestration-core-mobile.webp">
    <img src="../figures/orchestration-core.webp" alt="Which rules follow you across apps? Two clients ask to use the same project notes. The shared core checks each action against the same read-only rule." width="100%">
  </picture>
</a>

## One decision about access, even when you switch apps

You give a desktop assistant permission to read project notes. Later, you open the same project in a chat client. Should that client also be able to edit the notes?

The **Orchestration Core** is the shared code that evaluates requests. Each connected app translates its own events into a common form. The core checks which operations the client supports and which ones policy allows.

```text
Desktop editor ── adapter ──┐
                             ├── Shared rules ── decision and evidence
Chat client ───── adapter ──┘
```

Under a read-only policy, either client can request a permitted lookup. A write request must stop even if one app has an Edit button.

Use the core when several clients need consistent decisions. The host still supplies the actual storage and controls access to it. A Markdown guide alone cannot enforce that boundary.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the full kit with its protocol and installer libraries. Run the isolated core self-test before binding a single reference adapter. Add another host after the first result is reproducible.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Execution choices](../execution-router/README.md) · [Review levels](../review/README.md) · [Technical guide](../../../modules/orchestration-core/README.md)

## Configure

Choose the client and its allowed capabilities. Start with a provider-free request and verify that the core rejects an unsupported operation.

## What connects

- **Data flow** — Validated request → policy decision, result and evidence.
- **Host requirements** — Python, the installer package and host-supplied services for live work.
- **Required for full use** — [Orchestration Protocol](../protocol/README.md)

## Check the result

Run the core self-test with isolated services. A missing permission must block the operation.

## Remove it

Disconnect the calling adapter and retain its state.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
