# Orchestration Protocol

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Give clients and services a shared message format

**What it is**

The Orchestration Protocol defines how a connected client describes a request, identifies the session and receives a result. A versioned format lets both sides check what they understand.

**How it upgrades your harness**

An agent can move between compatible clients without each pair of applications inventing a separate message format. Session identity and explicit capabilities make mismatched replies and unsupported operations easier to detect.

<a href="../figures/protocol.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/protocol-mobile.webp">
    <img src="../figures/protocol.webp" alt="Two chats ask “Is it ready?” The same words can refer to two different jobs. Carry the session and message ID through the full exchange." width="100%">
  </picture>
</a>

## How does a reply find its way back to the right chat?

Two chats ask “Is it ready?” at the same time. One is about the cover design and the other is about a software release. The words alone cannot tell the system which conversation should get which answer.

A **protocol** is the agreement about what information travels with a request. Here is a simplified view of two messages, with most fields left out.

| Operation | Session | Message ID | Text |
|---|---|---|---|
| `message.submit` | Cover | 17 | Is it ready? |
| `message.submit` | Release | 18 | Is it ready? |

The session keeps each conversation separate. The message ID distinguishes individual requests. A version identifies which set of rules the sender used.

The operation catalog lists the requests the shared system understands. An adapter translates the app's local names into those requests. Start with the catalog if you are building a new client.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Keep the protocol directory beside the installer package in the full kit. Run the protocol self-test before writing an adapter. Start with a documented operation.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/orchestration-protocol/README.md)

## Configure

Choose the shared protocol version and permitted operations. Test a valid request and confirm that an unsupported operation is rejected.

## What connects

- **Data flow** — Client operation → validated message with capability references.
- **Host requirements** — Python and the kit installer package alongside the protocol.
- **Required for full use** — [Installer and Rollback](../installer/README.md)

## Check the result

Test one valid message and one invalid operation against the protocol verifier.

## Remove it

Restore a compatible protocol and core together.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
