# Reference adapters

**Harness Adapters** · [Understand](../../docs/parts/adapters/README.md#understand) · [Install](../../docs/parts/adapters/README.md#install) · [Configure](../../docs/parts/adapters/README.md#configure)

## What ships

The 52 entries include 27 exports with code, 10 guidance or example exports, 12 full-kit components and 3 external or design entries. The 27 include Prime/OMP contract utilities and n8n templates. A script in an export does not imply a working host connection.

Six reference adapters translate requests and responses for Codex, Claude Code, OpenCode, Pi, MOA and Antigravity. Hermes also checks profile surfaces. Cursor ships hook scripts. Native registration, host approval and a successful live call are separate checks.

The orchestration core evaluates policy in memory and can read its catalog, persist session memory and call bound local tools. Worker execution and external review need host callbacks. A provider-free check verifies decisions without running a model.

These adapters translate protocol events. For host configuration, a live tool probe and
rollback, use [native registration](../../docs/LOCAL-INTEGRATIONS.md). A host may require
approval or a restart before it will run the registered tool.

<a href="../../docs/parts/figures/adapters.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/adapters-mobile.webp">
    <img src="../../docs/parts/figures/adapters.webp" alt="Is your assistant connected yet? A reference adapter is the starting point for a working connection. A downloaded adapter alone cannot confirm that a live hook ran." width="100%">
  </picture>
</a>

Each directory contains one declarative harness manifest and a translation-only
adapter for the Universal Orchestration SDK v2. Shared policy stays in
`modules/orchestration-core`; these adapters only normalize harness-local events,
responses, readiness, and rollback signals.

Adapters are opt-in installer modules. Source qualification proves the portable
contract without changing a live harness. Runtime installation, shadow testing,
and activation remain separate states.

- `hermes/` — canonical Hermes OS reference
- `opencode/` — OpenCode plugin-event translation
- `pi/` — Pi extension-event translation
- `antigravity/` — Antigravity CLI-event translation
- `codex/` — Codex notification translation
- `claude-code/` — Claude Code hook-event translation
- `moa/` — MOA phase-event translation
- `cursor/` — Cursor JSON-hook translation plus an opt-in plugin template

`qualification.json`, `qualification-phase77.json`, and
`qualification-phase78.json` are immutable historical receipts. Current adapter
validity comes from each adapter's source-hash manifest plus a fresh provider-free
conformance run. A later installer change must not rewrite or falsely invalidate
that historical evidence.

Run `python modules/adapters/verify-adapters.py` for the provider-free reference
adapter matrix, including Cursor.
