# StarLotus documentation

Start with [Install StarLotus](UNIVERSAL-INSTALL.md). Choose **Recommended** for a local model, **Custom** for selected features or **Full** for every selectable pack and the core. Use the same installer for all three.

| I want to… | Open |
|---|---|
| Choose a starting level for my model | [Recommended builds](LOCAL-MODELS.md) |
| Understand a feature before installing it | [Module catalogue](parts/README.md) |
| Change a pack's mode or remove it | [Project controls](UNIVERSAL-INSTALL.md#change-your-mind) · [Pack settings](PACK-CONTROLS.md) |
| Tell a coding agent exactly what to install | [Copy the setup request](UNIVERSAL-INSTALL.md#give-this-to-a-coding-agent) |
| Try examples or export a portable pack | [Examples and standalone ZIPs](../GETTING-STARTED.md) |
| Trace a request through the harness | [Architecture](ARCHITECTURE.md) |

<a href="../assets/starlotus-map.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../assets/starlotus-map-mobile.webp">
    <img src="../assets/starlotus-map.webp" alt="Eight clients can connect to a shared core. It selects who can work and how to review the result. The client runs permitted work and reports evidence or gaps." width="100%">
  </picture>
</a>

## Operating guidance

Read [Authority Constitution](AUTHORITY-CONSTITUTION.md) to resolve conflicting instructions, [Retrieval Playbook](RETRIEVAL-PLAYBOOK.md) to choose sources, [Methodology Charter](METHODOLOGY-CHARTER.md) to plan and check work, and [Reasoning Effort](REASONING-EFFORT.md) to adjust analysis to the task.

<a name="reading-order-for-newcomers"></a>

## Advanced references

- [Managed core](QUICK-START.md) · [Upgrades and removal](UPDATE-AND-REMOVE.md) · [Step-by-step core setup](SMALL-MODEL-START.md)
- [Replication guide](REPLICATION-GUIDE.md) · [Maintainer snapshot boundaries](PRIVATE-SYSTEM-SNAPSHOT.md)
- [Operations](LLM-OPS-RUNBOOK.md) · [Orchestration](ORCHESTRATION-LAYER.md) · [Connectors](CONNECTOR.md)

<a name="install-just-this-part"></a>

## Use written guidance by itself

From your project folder, open the instruction file your client reads, such as `AGENTS.md` or `CLAUDE.md`. Point it to the specific document you want it to consult. For a chat client, paste the relevant section into a new conversation.
