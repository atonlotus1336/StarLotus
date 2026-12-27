# Knowledge Graph

[All parts](../README.md) · Memory and knowledge · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Who owns the service behind order exports?

**What it is**

A knowledge graph connects things by named relationships. A handbook might tell you which project handles orders. A service inventory tells you which tool that project uses. A separate register names the team responsible for that tool. This pack joins those records and shows the evidence behind each step.

**How it upgrades your harness**

Your assistant can follow an answer across files even when a department has changed names. Document retrieval finds the passage. MARM follows the links you specify. An ontology gives each project, service and team a stable ID and defines which kinds of things a link may connect. The result includes the current name and the older wording from the source.

<a href="../figures/knowledge-graph.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/knowledge-graph-mobile.webp">
    <img src="../figures/knowledge-graph.webp" alt="Handbook line 1 connects order exports to Fern. G1 links Fern to Import. G2 identifies the owner. Team T-04 supplies the current name." width="100%">
  </picture>
</a>

### Follow one answer

1. **Read the handbook.** Line 1 says order exports run in Fern.
2. **Look up the service.** Inventory record G1 says Fern uses the Import service.
3. **Check ownership.** Record G2 names the Data team. The directory lists that name and Data Operations under the same team ID, T-04.

The answer is **Data Operations**. The directory establishes the name change. Only G2 establishes ownership. Remove G2 and the assistant can still identify the Import service, but it must leave the owner unknown.

### Try both outcomes

From the extracted folder containing `modules`, open a terminal. These commands use fictional records. They never open your project files or contact a service.

[PowerShell or bash]

    python -B modules/knowledge-graph/graph.py --demo complete
    python -B modules/knowledge-graph/graph.py --demo missing

The second command deliberately returns exit code 1. Look for `missing_link`, a blank answer (`null`) and the missing relationship `owned_by`. The first verified step stays visible.

## Install

On the repository home page choose **Code**, then **Download ZIP**. Extract the archive and open a terminal in the folder that contains `installer`. Preview adding Knowledge Graph to one project. Replace the project path first.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part knowledge-graph

Review the preview and repeat with `--apply --yes` to install. The pack brings MARM and enables relevant guidance. It reads only the inputs provided to a query. To create a standalone ZIP instead, run the following command.

[PowerShell or bash]

    python -B installer/parts.py knowledge-graph --output ../knowledge-graph.zip --apply --yes

## Configure

Use the [setup guide](../../../modules/knowledge-graph/README.md) to define names and links, choose documents or supply authorized retrieval results. Keep private files outside the kit. Select one project per question.

Project guidance defaults to `auto`. Use `--mode watch` for observation only or `--mode off` to disable the project rule. Save changes with `--apply --yes`. A separately run command takes its own mode.

## Check the result

Look at the source for each step before relying on a name. A missing, unavailable or conflicting source can leave the question unanswered.

## Remove it

Preview the project command with `--remove`, then apply it. MARM stays if another selection still needs it. Your source documents remain untouched.
