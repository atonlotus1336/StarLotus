# Harness Adapters

[All parts](../README.md) · Harness interoperability · **Full kit + host**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Connect the interface you already use

**What it is**

Harness Adapters are the client-specific connectors that translate native events and responses for the shared core. Each connector can expose only the features its host actually supports.

**How it upgrades your harness**

You can keep a familiar interface while sharing selected decisions and checks with other clients. The compatibility information helps you identify which events need manual handling. A connector must be enabled and tested in its host.

<a href="../figures/adapters.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/adapters-mobile.webp">
    <img src="../figures/adapters.webp" alt="Is your assistant connected yet? A reference adapter is the starting point for a working connection. A downloaded adapter alone cannot confirm that a live hook ran." width="100%">
  </picture>
</a>

## My app is on the list. Why isn't it connected yet?

An **adapter** translates events from one application into requests StarLotus understands. For example, pressing Enter in a terminal and tapping Send in a chat app can both mean “submit this message.”

The kit includes reference adapters for **Hermes, Claude Code, Codex, OpenCode, Pi, Antigravity, MOA and Cursor**. A reference adapter demonstrates the translation for a client. The running client still has to use it.

### Three signs of progress

- A connection record means the kit knows which adapter you selected.
- A passing adapter test means sample events survived the round trip.
- A real message in a fresh client session lets you check whether that application used the integration.

If the first two pass and the third fails, inspect how the app loads the adapter. Reinstalling the same connection record will leave that step unfinished. Reading project instructions is also separate from loading a live adapter.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the quick start to create a reference connection for one client. Read the native adapter instructions and test within the permissions of that host before enabling anything live.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/adapters/README.md)

## Configure

Select only the clients you use. Verify each adapter against its manifest. Open a fresh project session to check whether its instructions loaded.

## What connects

- **Data flow** — Native client event ↔ core request and response.
- **Host requirements** — Choose one of the eight reference clients and verify its native hooks.
- **Required for full use** — [Adapter SDK](../adapter-sdk/README.md)
- **Optional companions** — [Adapter Conformance Tests](../conformance/README.md), [Token and Compute Controls](../token-compute/README.md)

## Check the result

Check the reference descriptor, then separately test a harmless native event.

## Remove it

Remove only the selected client registration.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
