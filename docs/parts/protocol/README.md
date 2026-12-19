# Orchestration Protocol

[All parts](../README.md) · Harness interoperability · **Full kit**

Give clients and the core one versioned format for requests and results.

A protocol is an agreement about the messages clients exchange. The operation catalog defines the requests the core understands. The envelope schema defines the fields around a request, including its identity and version. Clients can use different native names while agreeing on the same operation.

## Try it on a small example

**Before** — A chat client calls an event “send” and an editor calls it “submit”. Each integration has its own interpretation of what the backend should do.

**Try this** — Open the catalog and find `message.submit`. Compare it with the event in your client. In a test fixture, replace the operation with an unknown name and keep the rest unchanged.

**Expected result** — The valid request has a known meaning. The unknown operation should fail validation or negotiation before dispatch. A well-formed message still needs permission for the requested action.

**Watch for this** — If the client and core disagree on the protocol version, check the catalog and schema together. Changing only a version string can conceal a real incompatibility.

## How to use it

Keep the protocol directory beside the installer package in the full kit. Run the protocol self-test before writing an adapter. Start with a documented operation.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/orchestration-protocol/README.md)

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
