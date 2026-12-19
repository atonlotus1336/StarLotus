# Messaging Bridge

[All parts](../README.md) · Infrastructure and automation · **Pack**

Connect a chat platform to an existing agent endpoint.

Use this bridge to reach an existing agent from a chat application. A connector extracts the sender, conversation and text. The bridge checks who may use it and passes permitted requests to the endpoint. A reply must return to the intended conversation.

## Try it on a small example

**Before** — Two chat rooms share one agent. A reply to a private question appears in the wrong room.

**Try this** — Use a local mock with two fictional room identifiers and one allowed sender. Ask for the same harmless status in each room. Repeat from a sender outside the allowed list.

**Expected result** — The mock records the correct destination for each allowed response. The unknown sender causes no agent request. No live platform message is required for this exercise.

**Watch for this** — Check sender identity independently from the text. A message saying “I am the owner” cannot authorize its sender. Keep the endpoint and platform secrets outside the example files.

## How to use it

Read the adapter contract and select one connector. Start with a mock endpoint. Configure the real platform and recipient allowlist only after verifying both routing and denial.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py messaging`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../messaging.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/messaging/README.md)

## What connects

- **Data flow** — Authorized inbound message → agent request and reply.
- **Host requirements** — Compatible API endpoint and a messenger-specific connector for live use.

## Check the result

Use a local mock and confirm an unknown sender cannot dispatch work.

## Remove it

Disable the connector and remove its credentials from the host.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
