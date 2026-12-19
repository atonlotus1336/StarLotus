# Adapter SDK

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Connect a new harness by translating events and declaring capabilities.

The adapter software development kit (SDK) is for people connecting a client that has no suitable adapter. A manifest lists what the host can do. A small translator maps native events into common requests and maps responses back. The core remains responsible for shared decisions.

## Try it on a small example

**Before** — Every client implements its own review policy. Changing the policy requires a patch in every client.

**Try this** — Take a sample user message and map its role, content and session identifier into the documented request. Trace the result back to the client. Leave one unsupported operation out of the manifest.

**Expected result** — The original text survives the round trip. The bridge can reject an operation the client never negotiated. A host using Adaptive Communication can also consume the returned reply hint for that turn.

**Watch for this** — A manifest is a claim about capabilities. Check it against the host before enabling a feature. Never copy private keys or session credentials into an example manifest.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Start with the manifest and adapter templates in the SDK directory. Follow the six-method interface and run the SDK self-test. Use conformance tests to check your own implementation.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/adapter-sdk/README.md)

## Configure

Declare the harness capabilities and map local events to shared operations. Test translation and a rejected request before adding optional callbacks.

## What connects

- **Data flow** — Host events ↔ shared protocol messages.
- **Host requirements** — A host extension point and a capability manifest.
- **Required for full use** — [Orchestration Core](../orchestration-core/README.md)

## Check the result

Run the SDK self-test and check that the adapter reports unsupported operations.

## Remove it

Unregister the adapter.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
