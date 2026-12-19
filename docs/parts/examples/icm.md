# ICM Workspace · make the current step obvious

Interpretable Context Methodology uses structure to guide a workflow. This example is a manual trial inspired by the paper (Van Clief and McDermott, arXiv 2603.16021) and [ICM Architect](https://github.com/RinDig/icm-architect/tree/8bc2f5610d3843b3ffa31a142effe6b6337fef3c). It does not install the upstream skill.

Use a scratch project. Start at [the sample entry](icm-demo/START.md). Ask an agent to review the draft using only the indicated stage. The stage page names the required input, the work and the handoff.

**Expected result.** The agent reaches the draft in two reads after the entry page, flags one unsupported claim and stops for human review. An unrelated request should stop at the entry page. No production folders need to move.

A Master Index can point to START.md. The example also works by itself. Remove the example link to detach it.
