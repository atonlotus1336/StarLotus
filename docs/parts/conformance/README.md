# Adapter Conformance Tests

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Check that a client follows the shared protocol without contacting a model provider.

Choose conformance tests when you need to know whether a client speaks the shared protocol correctly. A fixture supplies a known input and expected behavior. The runner exercises the adapter, bridge and core together without contacting a model provider.

## Try it on a small example

**Before** — A custom adapter can echo a message. It still loses the session identifier or omits accounting when an operation fails.

**Try this** — Run the fake harness self-test. In a disposable fixture, make the adapter claim an operation it cannot translate. Compare the result with the unchanged fixture.

**Expected result** — The valid fixture establishes a baseline. The mismatch should produce a hold or a failed check. The failing operation tells the adapter author where to start investigating.

**Watch for this** — An offline pass cannot verify a live model, network access or a native hook. Keep a separate check that sends one harmless event through the real client.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the full kit and run the example from the conformance directory. Substitute your adapter only after the included example passes. Keep the failure report with the tested revision.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/conformance-kit/README.md)

## Configure

Pick the target adapter and its test driver. Run the provider-free checks and review any rejected operations before connecting a live account.

## What connects

- **Data flow** — Adapter and fixtures → pass or hold report.
- **Host requirements** — Python and a test or real adapter.
- **Required for full use** — [Adapter SDK](../adapter-sdk/README.md)

## Check the result

Run the included fake harness, then confirm an invalid fixture fails.

## Remove it

Remove the test integration.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
