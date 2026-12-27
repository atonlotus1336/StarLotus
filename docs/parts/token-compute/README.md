# Token and Compute Controls

[All parts](../README.md) · Performance and scaling · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Control how much work a request can consume

**What it is**

Token and Compute Controls is a shared library for budgeting model requests, planning how much context to reuse and recording resource use across adapters.

**How it upgrades your harness**

A connected harness can recognize a request that exceeds its budget before spending more resources. Usage records help you separate the cost of repeated input from the cost of generating an answer. Enforcement depends on the adapter passing accurate measurements.

<a href="../figures/token-compute.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/token-compute-mobile.webp">
    <img src="../figures/token-compute.webp" alt="Why can a short answer cost so much? The final reply says “All clear.” What else used the budget? Count the input, replies and review calls. Mark missing measurements as unknown." width="100%">
  </picture>
</a>

## Why was a two-word answer expensive?

An agent replies “All clear.” Before writing those words, it may have read a long document three times and requested two independent reviews. Shortening the reply saves very little in that situation.

**Token and Compute Controls** help a connected host budget requests, reuse eligible context and account for reported work. A token is a small unit of text the model processes.

| If the record shows… | Investigate… |
|---|---|
| The same long input on every request | Can the host reuse an unchanged, authorized portion? |
| Several workers reading the same file | Does each worker need the entire file? |
| A missing usage figure | Does this provider return accounting data? |

A missing number leaves the cost unknown. Compare the same task twice with the same scope and checks. Otherwise a cheaper run might simply have skipped work you needed.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the full kit and its local activation registry. Check the current profile before enabling controls on a test adapter. Compare matched tasks before changing a limit.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/token-compute-optimization/README.md)

## Configure

Set a request budget and decide which context may be reused. Compare two similar requests and check the reported usage before changing limits.

## What connects

- **Data flow** — Request and budget → admission, depth and usage record.
- **Host requirements** — A local activation registry and an integration that reports usage.
- **Required for full use** — [Orchestration Core](../orchestration-core/README.md)

## Check the result

Check accounting and rollback on a fixture before applying a budget.

## Remove it

Restore the previous activation snapshot.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
