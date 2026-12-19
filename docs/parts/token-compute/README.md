# Token and Compute Controls

[All parts](../README.md) · Performance and scaling · **Full kit**

Set request budgets, reuse context and track resource use across adapters.

Use this layer when you need to know what a task consumes across clients. A request budget limits permitted work. Context reuse avoids resending eligible material. Usage records show actual consumption when the host reports it. Reply length, reasoning depth and the number of workers affect different costs.

## Try it on a small example

**Before** — A short final answer makes a run look cheap even though several workers each read the same large file.

**Try this** — Give a test host a fixed request budget and the same sample input twice. Compare the recorded calls, reused context and remaining allowance. Change one source file and check the reuse decision again.

**Expected result** — The report separates observed usage from estimates. The host can explain whether it reused any context. A modified file needs fresh evidence before its previous result can be trusted.

**Watch for this** — Missing accounting data cannot establish a saving. With weak evidence the safe profile retains full depth. Its experimental stopping recommendation stays advisory.

## How to use it

Use the full kit and its local activation registry. Check the current profile before enabling controls on a test adapter. Compare matched tasks before changing a limit.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Technical guide](../../../modules/token-compute-optimization/README.md)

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
