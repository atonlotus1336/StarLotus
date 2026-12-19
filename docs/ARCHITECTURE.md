# Architecture and decision systems

[Home](../README.md) · [All 39 parts](parts/README.md) · [First setup](../GETTING-STARTED.md) · [Host compatibility](../COMPATIBILITY.md)

**What changes when you add a part?** Follow one request from a reader’s question to a verified outcome. You can try the first example using only Markdown. The second shows where a coding client and the shared core enter the picture.

## One request, two possible jobs

> The release notes say we accept CSV and PDF. Check that claim. Do not edit the draft.

The [sample workspace](parts/examples/icm-demo/START.md) says that only CSV has been verified. A useful answer is “CSV is verified. PDF is unverified. I suggest ‘The import tool accepts CSV.’ The draft is unchanged.”

If your chat cannot open local files, paste the question, the review instructions and the sample draft together. Label the draft as the text being checked.

Why leave the possibility of PDF support open? The available evidence tells us which format was verified. It says nothing about a failed PDF test.

| Question | Part | What changes in this example |
|---|---|---|
| May I edit? | [Constitution](parts/constitution/README.md) | The read-only request controls what the agent may do. |
| Which instructions apply? | [Master Index](parts/master-index/README.md) and [ICM](parts/icm/README.md) | Choose release review and open just the current stage and draft. |
| What supports the claim? | [Retrieval Playbook](parts/retrieval-playbook/README.md) | Separate the evidence in the review instructions from the claim in the draft. |
| How should I answer? | [Adaptive Communication](parts/adaptive-communication/README.md) | Say “unverified” when no PDF result exists and “failed” only when a test shows failure. Preserve the request to leave the file alone. |

You can stop here. A memory database, worker pool and live reviewer would add setup to a task that the supplied files already resolve.

Now imagine a different request.

> Add a warning when a user chooses an unverified format. Keep CSV imports working. Show the checks you ran.

This request changes software. It calls for a testable outcome, permission to edit a defined scope and evidence about behavior. The diagram shows how responsibilities can be divided in a connected host.

```mermaid
flowchart TD
    User["User request and permissions"] --> Host["Host application"]
    Host --> Adapter["Adapter translates the event"]
    Adapter --> Core["Shared core checks policy and capabilities"]
    Core --> T["T0–T4 execution decision"]
    Core --> S["S0–S4 review requirements"]
    T --> Work["Host authorizes and runs permitted work"]
    Work --> Evidence["Changed files and test results"]
    S --> Verify["Host evaluates evidence and required reviews"]
    Evidence --> Verify
    Verify --> Goal{"Acceptance conditions met?"}
    Goal -->|Yes| Done["Report verified results"]
    Goal -->|No| Open["Report gaps or continue within limits"]
```

The two branches answer independent questions. Selecting a worker does not choose a reviewer. The host must authorize execution, collect evidence and check the outcome. Individual guidance files also work outside this diagram.

## Read the decision before trusting the outcome

| Decision | What the host supplies | What to inspect |
|---|---|---|
| [Reasoning effort](parts/reasoning-effort/README.md) | Uncertainty, consequences and available controls | How much investigation is warranted? |
| [Execution](parts/execution-router/README.md) | Task, declared files, risk and a way to check behavior | Which lane did policy select, and did any worker start? |
| [Review](parts/review/README.md) | Scope, measured changes, risk facts and independent evidence | What level is required? Were the checks completed? |
| [Resource controls](parts/token-compute/README.md) | Limits, usage records and reusable context | Is the proposed work within budget? Which measurements are missing? |
| [Goalposts](parts/goalposts/README.md) | Original endpoint, test results and remaining limits | What is still open? Can the agent continue under the existing agreement? |

### T selects who may do the work

The [public policy](../modules/orchestration-core/core-policy.json) distinguishes a recommended lane from the lane allowed by current configuration. T0 uses deterministic tools. T1 stays with the current agent. T2 proposes a bounded worker. T3 adds coordination. T4 supports explicitly authorized autonomous work.

Suppose the warning changes two low-risk files and has an automated test. A bounded worker could qualify. In the shipped gated configuration, T0 and T1 are the promoted lower lanes. A T2 recommendation therefore resolves to T3. If the coordinated runtime is missing, the host must report that limitation. A routing decision alone creates no patch.

### S selects what needs checking

The [review policy](../modules/orchestration-core/review-policy.json) considers risk as well as size. A mechanical edit with independent proof can qualify for S0. A localized change can require S1. A changed test raises the floor to S2. An authentication or public interface change can require S3. System review at S4 requires confirmation.

For the warning example, changing the test raises the review floor to S2 even if the patch is short. For S2 the host checks the implementation review, an audit of the evidence and any specialist findings the policy requires. The parent controller reconciles those findings against the tested revision. Define two independent observations. CSV still imports. A sample unverified format displays the warning. If the host only tested CSV, the second condition remains open.

| Observation | What you may conclude |
|---|---|
| The classifier returns S2 in shadow mode. | The policy recommends that depth. No reviewer ran during classification. |
| A worker reports success. | A result is ready for inspection. Check scope and the source revision. |
| One of two required tests passed. | The project has partial evidence. Preserve the failed or missing check. |
| Both tests pass and required review evidence is accepted. | Report the verified behavior and any remaining limits. Separate permission is needed for publication. |

### Style is another independent choice

The [reply router](parts/reply-register/README.md) looks at the user’s wording. “How do I import a file?” favors Strict procedural steps. “Draft an import report” favors Flavored technical writing. “Is it ready?” favors a short answer. The same missing PDF check must remain visible in every style.

## Which parts do I actually need?

| If you have… | Start with… | Add later if needed |
|---|---|---|
| A chat window and a folder | [Four exercises](../GETTING-STARTED.md#start-without-a-terminal) | [Reasoning methods](parts/reasoning-shapes/README.md) or [writing guidance](parts/writing-standard/README.md) |
| A project that forgets past decisions | [MemoryWeaver](parts/memoryweaver/README.md) | [Memory Digest](parts/memory-digest/README.md) if your client has a startup hook |
| Several clients that need identical policy | [Full-kit setup](QUICK-START.md), [protocol](parts/protocol/README.md) and [adapters](parts/adapters/README.md) | [Conformance tests](parts/conformance/README.md) for a custom integration |
| More work than one worker can finish | [Parallelism](parts/parallel/README.md) and a supported host | [Orca](parts/orca/README.md) for independent jobs or [Herdr](parts/herdr/README.md) for isolated reviewers |

## Terms you will see

- A **host** or **harness** is the application that receives requests and controls which tools may run.
- An **adapter** translates messages. A **protocol** defines their shared format. The **core** applies shared rules.
- A **hook** runs at a specific event. A hook that runs after a command cannot block that command beforehand.
- A **fixture** is sample input with a known expected outcome. A **receipt** records what ran and what evidence it produced.
- **Shadow mode** reports what a policy would select. Check the host separately for enforcement and live activity.
- A **pack** contains selected files. A **profile** groups several parts. Neither grants access to your applications.

[Return to the catalog](parts/README.md) · [Check compatibility](../COMPATIBILITY.md) · [Update or remove an installation](UPDATE-AND-REMOVE.md)
