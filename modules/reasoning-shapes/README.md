# reasoning-shapes — experimental reasoning procedures

**Reasoning Shapes** · [Understand](../../docs/parts/reasoning-shapes/README.md#understand) · [Install](../../docs/parts/reasoning-shapes/README.md#install) · [Configure](../../docs/parts/reasoning-shapes/README.md#configure)

<a href="../../docs/parts/figures/reasoning-shapes.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/reasoning-shapes-mobile.webp">
    <img src="../../docs/parts/figures/reasoning-shapes.webp" alt="Can we reach the station by nine? Four ways to examine the same travel plan. Even unanimous answers need a current timetable." width="100%">
  </picture>
</a>

These four experimental procedures are written instructions. They can prompt
a model to compare answers, look for disagreement or ask for evidence.
Repeated answers may share the same mistake. Verify important conclusions
against a source or an executable test. No model size or accuracy threshold
has been established for these procedures.

## The four shapes (use the smallest that works)

1. **`self-consistency-method`** — answer the same question 3× independently, then
   vote; no majority → refuse. For facts and calculations.
2. **`ensemble-method`** — three personas (analytical, skeptical, pragmatic) answer
   separately, then reconcile. For judgment calls and reviews.
3. **`tree-of-thoughts-method`** — propose several next steps, prune with yes/no
   checks, go deeper. For puzzles and planning where the first idea is often wrong.
4. **`lats-method`** — tree search over *actions with checkable results* (does the
   test pass?). The most expensive; use it last.

## Install just this part

Copy the `.SKILL.md` files into wherever your harness looks for skills
(`~/.claude/skills/<name>/SKILL.md` for Claude Code, your skills dir for
Codex/Hermes/OpenCode) — or just paste a shape's protocol into a prompt. Each file
documents how to drive a **local Ollama model** through the shape with plain
`ollama run` calls, which is the whole point: reliability that survives without a
frontier model.
