# Small-model start — local open-source LLMs

**Installing into a project?** Use [the universal installer](UNIVERSAL-INSTALL.md) for all compatible packs, a profile or individual parts. It previews project changes and includes rollback.

Use this page when the agent has limited context. Give it
this file first. Do not ask it to read the whole repository.

## Goal

Install the solo-PC core, prove each step, and stop on the first failed check.

For a client installation, follow `QUICK-START.md`. Run only its deterministic
commands and record the returned status. Coding ability is not an installation
requirement.

For Linux or WSL, the first command is exactly:

```sh
python3 installer/kit.py install --target "$HOME/StarLotus" --data-dir "$HOME/StarLotus-data"
```

Do not create the directories first. Do not add `--apply` or `--yes` until this
command returns `DRY-RUN`. Never substitute an equivalent command.

Use this fixed transition table for the client install:

| Last result | Next command |
|---|---|
| Start | `python3 installer/kit.py install --target "$HOME/StarLotus" --data-dir "$HOME/StarLotus-data"` |
| `DRY-RUN` | `python3 installer/kit.py install --target "$HOME/StarLotus" --data-dir "$HOME/StarLotus-data" --apply --yes` |
| Install `PASS` | `python3 installer/kit.py doctor --target "$HOME/StarLotus"` |
| Doctor `PASS` | Stop. Report core installation complete. |

The solo-PC checklist later in this file is an optional topology exercise. It is
not part of the three-command client install.

## Rules for the agent

1. Perform one numbered step at a time.
2. After every command, record exactly one flag: `PASS`, `FAIL`, `BLOCKED`,
   `SKIPPED`, or `DRY-RUN`.
3. Never infer success from prose. Use the command output.
4. On `FAIL`, stop and report the command, exit code, and last useful line.
5. Do not enable VPS, second-PC, Telegram, Prime/OMP, or maintenance modules
   until the solo core passes.
6. Ask before installing packages, opening a port, writing production files,
   or changing a scheduled task.

## Words used here

- **Harness:** the agent application, such as Hermes, Codex, or Claude Code.
- **Gateway:** the authenticated chat API used by clients and Telegram.
- **Storage authority:** the only PC allowed to write the home disk and memory
  databases.
- **Profile:** a JSON or YAML file that selects a role and model route.

## Solo-PC checklist

1. Confirm Python 3.11 or newer: `python --version`.
2. Confirm local Ollama is reachable: `ollama list`.
3. Pick one installed instruct or coding model. Do not invent a model name.
4. Run the platform preflight from `installer/preflight/`.
5. Render the default topology:

   ```bash
   python modules/topology/configure-topology.py --role solo --output topology-local.json
   ```

6. Follow `docs/REPLICATION-GUIDE.md` sections 0–4 only.
7. Run `python modules/guards/test-dry-run-gate.py`.
8. From the checkout root, replay the recorded repair trials offline.

   [PowerShell or bash]

       python -I -S -B modules/benchmarks/repair_trial.py

9. Compare the counts with [the repair report](BLIND-REPAIRS.md). A completed
   replay checks the saved evidence. It does not test your installed model.
   Record fresh inference separately with its model digest and failures.

## Reliability ladder

If no deterministic check can verify a plain answer, load one procedure from
`modules/reasoning-shapes/`: self-consistency for facts, ensemble for reviews,
tree of thoughts for planning, and LATS only for actions with real pass/fail
feedback. No majority means `BLOCKED`, not a guessed answer.

## Completion record

Return this exact shape:

```json
{
  "solo_core": "PASS|FAIL|BLOCKED",
  "local_model": "<installed name>",
  "guard_test": "PASS|FAIL|BLOCKED",
  "repair_replay": "PASS|FAIL|BLOCKED",
  "next_optional_module": "none|telegram|vps|second-pc|prime-omp|maintenance"
}
```
