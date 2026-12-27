# Command Guards

[All parts](../README.md) · Safety and governance · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Check a command at the moment it could run

**What it is**

Command Guards is a Python check that compatible clients can place between a proposed command and its execution. The check can allow the request, require confirmation or deny it.

**How it upgrades your harness**

A connected harness gets a second decision point before a destructive operation. The model can overlook a risky target and the gate can still stop it. Only commands routed through the registered hook receive that protection.

The hook accepts a command string or a host-supplied argument list in `tool_input.argv`.
Use one representation. The hook checks recursive removal operands separately and
asks for review on malformed input. Policy patterns still apply. POSIX tokenization
is only an additional check on text. It cannot predict shell expansion, aliases,
PowerShell evaluation, links or the contents of scripts. Silence means no match.
Keep native restrictions enabled and confirm with a disposable example that
the host actually stops an action when the hook requests approval.

<a href="../figures/guards.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/guards-mobile.webp">
    <img src="../figures/guards.webp" alt="When should a command be stopped? The guard checks an action before a connected tool runs it. Verify that the host actually prevents a denied command from running." width="100%">
  </picture>
</a>

## Reading a cleanup command and running it are different events

An assistant is preparing a maintenance guide. It must be able to describe what deleting a folder would do. Later, someone asks it to perform the cleanup. That second request is where **Command Guards** belong.

A compatible host gives the guard a description of a proposed action before it runs. The guard checks the description against a policy and returns a decision.

| Decision | What the host should do |
|---|---|
| Allow | Continue through its usual permission checks. |
| Ask | Pause and show the person what needs approval. |
| Deny | Stop the action. |

There are two things to test. First, run the supplied examples against the policy to check that the guard recognizes a forbidden action. Then use a harmless simulated action to check that the host actually stops when the guard says Deny.

Adding a reminder to a chat can influence what the assistant proposes. Only a connected host can prevent execution.

## Install

Start with the self-test in the linked README. Attach a pre-execution hook in a disposable project. Keep the original policy so you can compare decisions after edits.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part guards

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py guards`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../guards.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/guards/README.md)

## Configure

Set the protected paths and command classes in the policy. Run the supplied dry-run tests, then connect the host's pre-action hook. A written reminder cannot enforce a block.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part guards --mode watch

## What connects

- **Data flow** — Proposed action → allow, ask or deny.
- **Host requirements** — Python and a host that can stop an action before execution.

## Check the result

Run the included dry-run gate tests, then verify a simulated denial stops dispatch in the host.

## Remove it

Remove the hook registration and verify the host’s previous protections.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
