# Modules — agentic-patterns additions (2026-07-31)

[Understand the 49 parts](../docs/parts/README.md) · [Install](../docs/UNIVERSAL-INSTALL.md) · [Configure](../docs/PACK-CONTROLS.md)

<a href="../docs/parts/figures/catalog.png">
  <picture>
    <source media="(max-width: 740px)" srcset="../docs/parts/figures/catalog-mobile.png">
    <img src="../docs/parts/figures/catalog.png" alt="The nine categories cover foundation, context, memory, reasoning, safety, orchestration, performance, automation and communication. Shared tools connect clients." width="100%">
  </picture>
</a>

Self-contained modules for safety, reasoning, topology, messaging, governed
workers, and verified maintenance. Each ships with a verification path.

## guards/ — dry-run destructive-command gate

A deterministic PreToolUse safety gate: policy-as-data (`destructive-patterns.json`),
a hook (`dry-run-gate.py`) that predicts effects and returns ask/deny verdicts,
and a self-test (`test-dry-run-gate.py`) that replays every rule's named
failing input plus negative controls. **Run the test first** — it passes out
of the box against the shipped template. Then edit the `example-vault`
patterns to your real paths and add your own incident-derived deny rules
(the `example-incident-deny` entry shows the shape). Design rules inherited
from the source system: deny is checked before any allow exemption; every
rule must name a failing input; a false positive costs one keypress, so
`ask` is the default and `deny` requires an incident citation.

## reasoning-shapes/ — portable reliability for small models

Four method skills (single context, file+shell, no subagents) that carry
reliability in the *procedure* instead of the model: `self-consistency-method`
(N blind attempts + majority vote; refuses on no-majority),
`ensemble-method` (persona-diverse voters + aggregation),
`tree-of-thoughts-method` (K alternatives, boolean-flag pruning — never
numeric rubrics), `lats-method` (tree search over checkable actions).
Drop into any skills directory; each documents driving a local model via
`ollama run` subprocesses. Escalation ladder: plain loop → self-consistency
→ ensemble → ToT → LATS; use the smallest shape that works.

## recipe-miner/ — agent workflow memory

Scans a completed session transcript (Claude Code JSONL) for repeatable
3–6 step shell procedures and stages draft candidates. It **never installs**
anything — staging + human review is the only path in. Configure via
`SKILL_STAGING` and `SKILLS_STORE` env vars; wire as a SessionEnd hook.
Candidates are hash-deduped against a ledger so rejected proposals are
never re-proposed.

## topology/ — solo first, remote roles optional

Makes one PC the default storage and orchestration authority. VPS and
second-PC profiles use authenticated APIs and keep the dashboard loopback-only.

## messaging/ — Telegram and generic messenger adapters

Includes the vendor-neutral adapter contract plus a deny-by-default Telegram
long-poll adapter, sender allowlist, setup guide, and self-test.

## prime-omp/ — governed coding workers

Prepares checksum-bound, disabled local configuration for Prime Agent and OMP.
Hermes remains responsible for applying and verifying returned patches.

## verified-maintenance/ — backup-gated improvement

Runs daily, weekly, or monthly report-only improvement commands only after the
corresponding backup command succeeds, with JSON evidence for every execution.
