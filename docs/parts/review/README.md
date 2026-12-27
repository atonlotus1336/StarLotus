# Review Evaluator · S0–S4

[All parts](../README.md) · Safety and governance · **Included in core**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Match review depth to the risk of a change

**What it is**

The Review Evaluator is a built-in decision in the orchestration core. Its S0 through S4 levels describe the review a proposed change needs, independently of which tools or workers produced it.

**How it upgrades your harness**

A short edit with serious consequences can receive independent scrutiny, while a routine change can take a lighter path. A chosen level tells you which checks to expect. Look for the actual review results before treating a change as cleared.

<a href="../figures/review.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/review-mobile.webp">
    <img src="../figures/review.webp" alt="How much review does a change need? Risk and evidence can outweigh the number of lines changed. A worker’s success message cannot replace the required checks." width="100%">
  </picture>
</a>

## Why can a tiny change need a serious review?

A developer changes the default visibility of a new document from private to shared. The edit fits on one line. The important question is whether a guest can now read something they shouldn't.

The **S level** describes the review that the change deserves. The **T level** describes who does the work. A simple edit can need a specialist to check access across several accounts.

When a report recommends S3, look for a separate record of who reviewed the change, what they checked and whether the check passed. The default policy can recommend a review before anyone has performed it.

## How the five levels differ

| Level | What earns this level | What to look for |
|---|---|---|
| S0 | Mechanical change with independent checks, no material unknowns or risk triggers, at most 2 files, 80 changed lines and 1 subsystem | Repeatable checks and a recorded result. No reviewer model call. |
| S1 | A localized change, or insufficient evidence for S0 | A focused review of the implementation alongside the checks. |
| S2 | Tests or gates changed, behavior lacks evidence or a specialist is needed | Check the evidence itself and include the relevant specialist when triggered. |
| S3 | Security, public interfaces, persistence, concurrency, architecture or multiple subsystems | Examine boundaries and failure modes across the affected code. |
| S4 | A system review request or a scope beyond the S3 ceiling of 40 files | Broader audit, accumulated technical debt and improvement review. Explicit confirmation is required. |

Risk can outweigh size. A checkpoint covers one progress check (S0–S1). A phase covers one stage of work (S0–S3). A plan covers the proposed work as a whole (S1–S4). Reviewing the entire system requires S4. If a required level exceeds the permitted range, the result is inconclusive. Do not treat the lower displayed level as a pass.

The shipped review policy runs in **shadow mode**. Classification reports what should happen without calling a reviewer. Check `review_completed` separately. A host must collect evidence, authorize the reviewers and check the final outcome.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the full kit and its shared review policy. Begin with the provider-free checks. Only connect live reviewers after the host verifies permissions, the complete reviewer set and its budget.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Review policy](../../../modules/orchestration-core/review-policy.json) · [S4 scenarios](../../../modules/orchestration-core/starlotus_core/review/S4-SCENARIOS.md) · [Technical guide](../../../modules/orchestration-core/starlotus_core/review/README.md)

## Configure

Choose the review depth independently of execution. Specify the evidence the reviewer must see and reserve the final decision for the authorized owner.

## What connects

- **Data flow** — Change evidence and risk → required review level. A separate review produces findings and a verdict.
- **Host requirements** — Local evidence and any reviewers required for the selected review level.
- **Required for full use** — [Orchestration Core](../orchestration-core/README.md)
- **Optional companions** — [Herdr Review Host](../herdr/README.md)

## Check the result

Missing required evidence prevents completion even when a worker says it succeeded.

## Remove it

Restore the previous review policy without discarding open findings.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
