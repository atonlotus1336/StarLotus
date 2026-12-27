# Adapter Conformance Tests

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Check a connector before relying on it

**What it is**

Adapter Conformance Tests are offline checks for how a connector handles requests, responses and unsupported features. They use known inputs and expected outcomes.

**How it upgrades your harness**

A maintainer can catch a broken translation after an update without paying for a model call. Passing the suite gives you evidence about the message contract. Check credentials and live delivery separately.

<a href="../figures/conformance.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/conformance-mobile.webp">
    <img src="../figures/conformance.webp" alt="What can an echo test miss? Use a test client with known inputs and expected replies. A local test checks the agreement between programs. Live access needs its own test." width="100%">
  </picture>
</a>

## An echo test passed. What else could be wrong?

An adapter sends “hello” and receives “hello.” It might still return the reply to the wrong session or lose the error details when an operation fails.

**Conformance tests** exercise the agreement between a client and the shared core. They use prepared inputs with known outcomes, so a developer can repeat the test without paying for a model call.

| A useful test asks… | A failure would look like… |
|---|---|
| Did the session ID survive translation? | The reply arrives without its original conversation. |
| Can the adapter handle everything it advertises? | It declares an operation it cannot translate. |
| Can the client recognize a rejected request? | The adapter turns an error into an empty success. |

Begin with the included fake client. A passing run establishes a comparison point for your own adapter. Account sign-in, network access and a real model reply need separate checks.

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
