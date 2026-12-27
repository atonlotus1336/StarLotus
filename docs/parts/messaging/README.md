# Messaging Bridge

[All parts](../README.md) · Infrastructure and automation · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Let a chat channel reach an existing assistant

**What it is**

The Messaging Bridge translates messages from a supported chat platform into requests for an existing agent endpoint. Its routing information identifies the sender and where the reply belongs.

**How it upgrades your harness**

Your harness can serve a second interface while keeping access and reply destinations explicit. Use it when the agent already works locally and you want to reach it through chat. You configure the endpoint, platform credentials and sender permissions.

<a href="../figures/messaging.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/messaging-mobile.webp">
    <img src="../figures/messaging.webp" alt="Which chat gets the reply? Two messages arrive at the same agent. Keep the sender and chat together. Keep each reply in the authorized conversation where the request began." width="100%">
  </picture>
</a>

## A private question lands in the team chat

You ask an agent about an invoice in a direct message. At the same time, someone in a group asks for the lunch menu. Both messages reach the same agent. Where should each reply go?

The **Messaging Bridge** gives the connector a way to carry the sender and the conversation along with the text. A connector is the piece that understands a particular chat app.

| Incoming message | First decision | Destination for the reply |
|---|---|---|
| Your private invoice question | Check that your account can ask | Your original private conversation |
| A permitted group request | Check the sender and the group's rules | The original group thread |
| A stranger asking for the invoice | Reject before the agent runs | No invoice leaves the system |

Ask the connector to handle these three messages against a local stand-in for the agent. Deliver the lunch reply first. If the invoice follows it into the group, the connector lost track of the conversation.

The pack provides the agreement a connector must follow. You still need a chat platform, a connector and an agent that can receive the request. A daily reminder belongs in a scheduler such as n8n.

## Install

Read the adapter contract and select one connector. Start with a mock endpoint. Configure the real platform and recipient allowlist only after verifying both routing and denial.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part messaging

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py messaging`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../messaging.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/messaging/README.md)

## Configure

Choose a channel, permitted senders and allowed destinations. Start with a local synthetic message. Keep credentials outside the repository.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part messaging --mode watch

## What connects

- **Data flow** — Authorized inbound message → agent request and reply.
- **Host requirements** — Compatible API endpoint and a messenger-specific connector for live use.

## Check the result

Use a local mock and confirm an unknown sender cannot dispatch work.

## Remove it

Disable the connector and remove its credentials from the host.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
