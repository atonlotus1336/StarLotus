# Herdr Review Host

[All parts](../README.md) · Performance and scaling · **External host**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Give reviewers separate working sessions

**What it is**

Herdr Review Host is an external environment for running eligible reviewers in separate sessions. It provides a place to inspect the work while the parent evaluator retains the final decision.

**How it upgrades your harness**

A harness can collect an independent assessment without requiring the original author to review its own assumptions. Use it when you need separate review sessions and can supervise the host on the operating system doing the work.

<a href="../figures/herdr.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/herdr-mobile.webp">
    <img src="../figures/herdr.webp" alt="Who decides whether a fix passes? A reviewer finds that the importer drops the last row. Herdr hosts the review. The parent keeps the final decision." width="100%">
  </picture>
</a>

## Who gets to review the change?

A reviewer finds that a new importer drops the last row of a file. The reviewer needs the proposed change, a small sample and the test result. Giving that reviewer permission to rewrite the live importer would change the job entirely.

**Herdr** can host separate review sessions. The parent agent decides what each reviewer may see and keeps responsibility for the verdict.

> A useful finding might read “The sample contains 12 rows. The import result contains 11. The final row has no line break.”

The parent can now reproduce that case. A message saying only “review finished” gives it nothing to verify.

Herdr is an external host for eligible S1–S4 reviews. S0 needs no reviewer. Check availability in the environment running the review. A successful Windows check cannot establish that a separate Linux session can launch the same host.

## Install

Use the separate [Execution Providers pack](../execution-providers/README.md#understand) to check readiness and test a host binding before handing it work.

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
