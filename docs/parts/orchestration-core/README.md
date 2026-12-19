# Orchestration Core

[All parts](../README.md) · Agent orchestration · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Apply one set of authority, capability and execution rules across connected clients.

Choose the shared core when multiple clients should follow the same rules. An adapter converts a client event into a common request. The core checks the request against policy and capabilities, then returns a structured decision or result. The host supplies the services and permissions needed to act.

## Try it on a small example

**Before** — Two clients handle the same project differently. One asks for review and the other assumes it can proceed.

**Try this** — Give two reference adapters the same bounded task, permissions and review facts. Inspect the translated requests, selected execution path and review classification.

**Expected result** — Equivalent evidence under the same policy should produce consistent decisions. If a host lacks a capability, the response should expose the limitation. A routing response alone starts no worker.

**Watch for this** — Change only the available permissions. Verify that neither client can grant itself a capability by including a persuasive instruction in the user message.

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
