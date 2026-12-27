# Adapter SDK

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Build support for a client of your own

**What it is**

The Adapter SDK is a developer library for translating a client's events into the shared protocol and declaring the operations that client supports.

**How it upgrades your harness**

A developer can connect a new interface while reusing the same policy and validation rules. This limits the custom code to the differences in the client. If your client already has an adapter, start with Harness Adapters.

<a href="../figures/adapter-sdk.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/adapter-sdk-mobile.webp">
    <img src="../figures/adapter-sdk.webp" alt="How does a new app join the system? A classroom app has a button called Send question. The app keeps its own buttons. Unsupported actions must be reported." width="100%">
  </picture>
</a>

## What would it take to connect a chat app you built yourself?

Suppose a classroom app has a **Send question** button. It can display a text reply but cannot run commands. The **Adapter SDK**, or software development kit, gives a developer the pieces to connect that app while describing its limits.

1. Write a manifest, a short declaration of the operations the app supports.
2. Translate a button press into a StarLotus message. Keep the classroom session ID attached.
3. Translate the response back into something the app can display.
4. Test a request to run a command. The integration should report that the operation is unavailable.

The adapter handles translation. The shared core still decides which requests are permitted. If the classroom app already has a suitable adapter, start with Harness Adapters and skip writing a second one.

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
