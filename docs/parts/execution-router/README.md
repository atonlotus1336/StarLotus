# Execution Router · T0–T4

[All parts](../README.md) · Agent orchestration · **Included in core**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Select a way to carry out each task

**What it is**

The Execution Router is a core decision that selects an execution tier from T0 through T4. The choices range from using a tool directly to coordinating workers under an authorized plan.

**How it upgrades your harness**

The harness can avoid starting a team for a simple request and identify work that needs stronger coordination. Compare the recommended route with the actual route to see what the host was able and allowed to run.

<a href="../figures/execution-router.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/execution-router-mobile.webp">
    <img src="../figures/execution-router.webp" alt="Who should handle this task? The router recommends a path. The host checks whether it is available. Check the actual route. A recommendation does not start a worker." width="100%">
  </picture>
</a>

## The router chose T3. Is anyone working yet?

A task can be assigned a route before a single worker starts. The **Execution Router** weighs the task's scope, risk and available checks to decide who should handle it. Your host, the app running the assistant, then has to start the work.

Imagine a two-file repair with a clear test. One worker might be enough. A policy that has not approved that worker route can still send the assignment to a coordinator. In the example below you can see both decisions in the same response.

## How the five lanes differ

| Lane | Who works | Example recommendation |
|---|---|---|
| T0 | Direct, deterministic tools | Replace an exact typo in one low-risk file with a check of the intended change. |
| T1 | The current client’s own agent | Improve one low-risk message with a clear behavior check. |
| T2 | One Oh My Pi (OMP) worker with a defined assignment | Change a function and its companion file within the two-file limit and verify the result. |
| T3 | Prime Agent coordinates workers under the host’s rules | Investigate an ambiguous failure, plan a migration or handle a task with insufficient evidence for a lower lane. |
| T4 | An authorized autonomous loop with durable progress | Pursue an explicitly autonomous local goal under its agreed limits. |

These are examples of candidate routes. In gated mode, the router can choose a lower tier directly only if policy has enabled it. The public defaults approve T0 and T1. A T2 recommendation therefore resolves to T3 under that policy.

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

T3 and S3 can appear together by coincidence. The number after T never sets the S level. You still need authorization to spend money, publish or change files outside the agreed scope. [Review depth](../review/README.md) is chosen separately.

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
