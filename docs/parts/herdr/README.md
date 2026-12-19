# Herdr Review Host

[All parts](../README.md) · Performance and scaling · **External host**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Host isolated reviewers while the parent evaluator retains the verdict.

Use Herdr when a supported environment can run isolated reviewers. A reviewer receives a bounded packet and reports findings. The parent checks evidence and decides the verdict. Herdr supplies a place to run eligible reviewers for S1 through S4. S0 requires no reviewer.

## Try it on a small example

**Before** — A review tool prints “passed” and the project closes even though a required check is missing.

**Try this** — Prepare a mock review packet with an omitted test result. Give the reviewer permission to report findings only. Ask the parent whether the evidence is sufficient for completion.

**Expected result** — The reviewer can identify the missing result. The parent keeps the task open and requests the missing evidence. No reviewer receives permission to apply a fix.

**Watch for this** — A working connection on one operating system establishes nothing about a second environment. Verify the host that actually starts the reviewers. S4 still needs explicit confirmation.

## Install

This component runs outside StarLotus. There is no standalone installer in this kit. Check [host requirements](#what-connects) before connecting your own service.

### How to use it

Install the external host separately if you need it. First validate the shared review policy without a provider. Then check supervision, report-only access and budget limits in a disposable session.

[Review host requirements](../../../modules/orchestration-core/starlotus_core/review/README.md) · [Third-party notices](../../../THIRD-PARTY-NOTICES.md)

## Configure

Verify the reviewer host in the same operating environment as the evaluator. Set report-only access and a time limit. Keep the final verdict with the parent.

## What connects

- **Data flow** — Review assignment → isolated reviewer output.
- **Host requirements** — Herdr installation and a qualified integration for the host OS.
- **Required for full use** — [Review Evaluator · S0–S4](../review/README.md)

## Check the result

Verify that a reviewer can report findings but cannot issue the parent verdict.

## Remove it

Drain reviewer processes and restore the previous review transport.

## Origin

External Herdr reviewer host. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
