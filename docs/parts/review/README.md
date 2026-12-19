# Review Evaluator · S0–S4

[All parts](../README.md) · Safety and governance · **Included in core**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Set review depth independently from the execution tier.

Use this when you need to know how much independent checking a change deserves. S means review depth. T means execution strategy. The two decisions can differ even for one file. The shared classifier reads evidence, scope and risk. It returns a level, reasons and any conditions that prevent a review from running.

## How the five levels differ

| Level | What earns this level | What to look for |
|---|---|---|
| S0 | Mechanical change with independent checks, no material unknowns or risk triggers, at most 2 files, 80 changed lines and 1 subsystem | Repeatable checks and a recorded result. No reviewer model call. |
| S1 | A localized change, or insufficient evidence for S0 | A focused review of the implementation alongside the checks. |
| S2 | Tests or gates changed, behavior lacks evidence or a specialist is needed | Check the evidence itself and include the relevant specialist when triggered. |
| S3 | Security, public interfaces, persistence, concurrency, architecture or multiple subsystems | Examine boundaries and failure modes across the affected code. |
| S4 | A system review request or a scope beyond the S3 ceiling of 40 files | Broader audit, accumulated technical debt and improvement review. Explicit confirmation is required. |

Risk can outweigh size. A checkpoint permits S0–S1, a phase permits S0–S3, a plan permits S1–S4 and system scope requires S4. If a required level exceeds the permitted range, the result is inconclusive. Do not treat the lower displayed level as a pass.

The shipped review policy runs in **shadow mode**. Classification reports what should happen without calling a reviewer. Check `review_completed` separately. A host must collect evidence, authorize the reviewers and check the final outcome.

## Try it on a small example

**Before** — A worker edits four lines and reports success. The file controls who can sign in, but a small line count hides the risk.

**Try this** — Compare four changed lines in a help page with four lines in an authentication module. Supply measured scope and independent validation for the help page. Mark the second change as security-sensitive.

**Expected result** — A qualifying mechanical correction can receive S0. Authentication changes raise the review requirement to at least S3. Both decisions still need evidence of the actual checks before anyone claims completion.

**Watch for this** — Remove independent validation from the first example. The S0 shortcut disappears. If the current scope cannot support the required depth, an inconclusive result means the task still needs attention.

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
