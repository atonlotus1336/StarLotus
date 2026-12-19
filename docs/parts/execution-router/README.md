# Execution Router · T0–T4

[All parts](../README.md) · Agent orchestration · **Included in core**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Choose direct tools, a native agent, a bounded worker, coordinated workers or authorized autonomy.

Use the T levels to decide who should do a coding task. The router looks at declared files, risk, complexity, verification and explicit intent. A semantic assertion states the behavior that must remain true. This helps distinguish an exact edit from an open-ended investigation.

## How the five lanes differ

| Lane | Who works | Example recommendation |
|---|---|---|
| T0 | Direct, deterministic tools | Replace an exact typo in one low-risk file with a check of the intended change. |
| T1 | The current client’s own agent | Improve one low-risk message with a clear behavior check. |
| T2 | One Oh My Pi (OMP) worker with a defined assignment | Change a function and its companion file within the two-file limit and verify the result. |
| T3 | Prime Agent coordinates workers under the host’s rules | Investigate an ambiguous failure, plan a migration or handle a task with insufficient evidence for a lower lane. |
| T4 | An authorized autonomous loop with durable progress | Pursue an explicitly autonomous local goal under its agreed limits. |

These are examples of candidate routes. In gated mode only approved lower lanes can be selected directly. The public defaults approve T0 and T1. A T2 recommendation therefore resolves to T3 under that policy.

### Read a real routing result

In the response to `routing.prime.select`, inspect the payload. These fields come from the [two-file routing test](../../../installer/tests/test_governance_routing.py) with low risk and a pytest check.

```json
{
  "recommended_lane": "T2",
  "actual_lane": "T3",
  "actual_lane_reason": "RECOMMENDED_LANE_NOT_PROMOTED",
  "classification_only": true,
  "execution_started": false
}
```

The router recommended one worker. Policy selected coordination instead. No worker started. Look for a separate execution record from the host before reporting progress.

A lane does not grant permission to spend money, publish or change files outside the agreed scope. [Review depth](../review/README.md) is chosen separately.

## Try it on a small example

**Before** — A simple spelling change recruits several workers. A deceptively small authorization change receives the same treatment as ordinary text.

**Try this** — Compare a one-file typo correction with the assertion “only the heading changes” against a request to change who may export records. Look at both the recommended lane and the actual lane.

**Expected result** — The first task can qualify for T0. The second calls for T3 coordination. The policy can keep a recommendation on a more conservative path. Review requirements remain a separate decision.

**Watch for this** — Remove the file list and acceptance check. The router has less evidence for a low-cost route. A request for a quick answer cannot on its own authorize autonomous execution.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Use the full core through a compatible client. Inspect the routing response on a sample task before you connect a worker. Confirm which execution lanes the host actually supports.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Execution policy](../../../modules/orchestration-core/core-policy.json) · [Implementation](../../../modules/orchestration-core/starlotus_core/execution_value_router.py)

## Configure

Declare the task, allowed scope and available execution paths. Compare the recommended lane with the lane actually selected. Do not authorize workers from a recommendation.

## What connects

- **Data flow** — Task with risk and scope → execution tier and reason.
- **Host requirements** — A host that implements the selected execution path.
- **Required for full use** — [Orchestration Core](../orchestration-core/README.md)
- **Optional companions** — [Prime + OMP](../prime-omp/README.md), [Adaptive Parallelism](../parallel/README.md)

## Check the result

An ordinary request must not silently authorize T4. Check the actual path taken.

## Remove it

Restore the previous core routing policy.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
