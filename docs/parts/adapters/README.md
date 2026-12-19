# Harness Adapters

[All parts](../README.md) · Harness interoperability · **Full kit + host**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Connect one supported client to shared services using its own event format.

Pick an existing translator when your host is already represented. The eight reference clients are Hermes, Claude Code, Codex, OpenCode, Pi, Antigravity, MOA and Cursor. They have different event formats and capabilities. A reference adapter shows how that client can talk to the core.

## Try it on a small example

**Before** — You select a client in the installer and expect every native message to use the kit immediately.

**Try this** — Choose one client. Inspect its manifest and use the supplied test driver to observe a harmless event. Then check whether the real application actually emits that event to the installed adapter.

**Expected result** — The reference test establishes that translation works. A separate observation in your host establishes that the event reached the bridge. For a styled reply, check that the client also used the returned hint.

**Watch for this** — If only the fixture works, check the host extension point and activation state before changing the shared policy. A notification after an action cannot block it beforehand.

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
