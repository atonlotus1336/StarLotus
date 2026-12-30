# StarLotus

Give a coding assistant local search with source citations, advisory command review and project rules you can remove. Start with a disposable project.

[Either] Try the [five-step check](docs/INDEPENDENT-TRIAL.md) from a trusted checkout with Python 3.11 or newer.

    python -I -S -B installer/lib/trial.py

The trial builds a sample index, checks a citation, follows two links, rejects missing evidence and restores temporary settings. It needs no account or model. The [command guard](modules/guards/README.md) has its own 67 tests.

<a name="install-with-your-agent"></a>

## Install StarLotus

| Setup | Choose it for | Included in a fresh project |
|---|---|---|
| [**Essentials**](docs/UNIVERSAL-INSTALL.md#essentials) | Everyday coding | Project rules, local search and command review |
| [**Advanced**](docs/UNIVERSAL-INSTALL.md#advanced) | Checking proposed edits | Essentials plus context budgeting, draft validation, change previews and project review |

[Either] Preview Essentials from the full checkout. Replace the path with an existing project outside StarLotus. Use `advanced` for the second setup.

    python -B installer/integrate.py --project "../my-project" --setup essentials

Review the proposed files and clients. Follow [apply, verify and undo](docs/UNIVERSAL-INSTALL.md#apply-and-verify) or [give the setup to your agent](docs/UNIVERSAL-INSTALL.md#give-this-to-a-coding-agent). Existing selections are retained by default. The small [Essentials ZIP](docs/LOCAL-INTEGRATIONS.md) runs standalone tools without the project installer.

[Either] Run the guard before connecting it. In its self-test, 67 cases exercise the included policy.

    python -B modules/guards/test-dry-run-gate.py

**Host limits.** Native registration is opt-in. The command guard is an advisory list of known destructive patterns. It can be bypassed. Enforcement requires a host hook and is unsupported on Hermes. [Check client support](docs/BENCHMARKS.md#what-works-inside-a-host) before relying on an integration.

<a name="experimental-presets"></a>
<a name="how-many-layers-should-a-local-model-start-with"></a>
<a name="choose-a-level-for-your-local-llm"></a>
<a name="recommended-builds"></a>

## Five local LLM levels

**Choose by task.** Both setups work without a level. Preview one short instruction at a time, or let Auto choose from the task and available context. Levels never grant permissions.

| Level | Use it to |
|---|---|
| [1 · Focus](docs/LOCAL-MODELS.md#level-1) | Follow a short brief |
| [2 · Validation](docs/LOCAL-MODELS.md#level-2) | Check an edit and a boundary case |
| [3 · Retrieval](docs/LOCAL-MODELS.md#level-3) | Find and verify source evidence |
| [4 · Review](docs/LOCAL-MODELS.md#level-4) | Investigate regressions and affected callers |
| [5 · Coordination](docs/LOCAL-MODELS.md#level-5) | Plan related changes and verify them together |

[Either] This preview uses no model and writes no files.

    echo find callers | python -B installer/lib/assistance.py --level auto

[Use a level or assess a local model](docs/LOCAL-MODELS.md) · [Index selected Python files](docs/REPAIR-WORKFLOW.md#find-code-before-an-edit) · [Measure ordinary work](docs/REPAIR-WORKFLOW.md#measure-ordinary-work)

## What the evidence shows

- **Local guidance is optional.** Across four runs of eight short tasks, search alone passed 10/32 cases, Auto passed 9/32 and Level 3 passed 10/32. [Results and replay](docs/ADAPTIVE-RESULTS.md)
- **Guide search improved.** On [100 development questions](docs/SEARCH-REVIEW.md), revised search ranked the intended guide first 87 times versus 73 with earlier search. It ranked in the top three 97 times versus 91.
- **Coding gains remain unproven.** In [30 Python issues](docs/DECISION-RESULTS.md), models chose an upstream file 47/60 times with Essentials, 45 with keyword and 39 with stock search. Each condition passed 1/12 gradable attempts. Essentials had three regressions versus one each for the others.

<a name="upgrade-catalog"></a>
<a name="choose-your-upgrades"></a>
<a name="start-with-one-part"></a>

## Module catalogue

The [complete catalogue](docs/parts/README.md) covers **52 parts**, 37 selections and nine profiles. Advanced users can [choose specific packs](docs/UNIVERSAL-INSTALL.md#custom) or [preview all 37 packs and the shared core](docs/UNIVERSAL-INSTALL.md#full). External services require separate setup.

## Configuration and removal

[Manage pack settings](docs/PACK-CONTROLS.md) · [Undo project changes](docs/UNIVERSAL-INSTALL.md#change-your-mind) · [Remove a managed installation](docs/UPDATE-AND-REMOVE.md)

## Advanced documentation

<details>
<summary>See how clients connect to the shared core</summary>

<a href="assets/starlotus-map.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="assets/starlotus-map-mobile.webp">
    <img src="assets/starlotus-map.webp" alt="Clients connect to the shared core for routing and review. The client runs permitted work and reports its results." width="100%">
  </picture>
</a>

[Open the full diagram](assets/starlotus-map.webp)

</details>

[Architecture](docs/ARCHITECTURE.md) · [Documentation](docs/README.md) · [Research and limitations](docs/EVIDENCE.md) · [Compatibility](COMPATIBILITY.md) · [Attribution](ATTRIBUTION.md)

StarLotus is distributed under [GNU GPL version 3](LICENSE). See the [distribution guide](PRIVATE-DISTRIBUTION.md) and [third-party notices](THIRD-PARTY-NOTICES.md). Maintainers should read [AGENTS.md](AGENTS.md) and the Git-only file `KIT-MAINTENANCE.md`.
