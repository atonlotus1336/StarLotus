# Reasoning Shapes

[All parts](../README.md) · Cognitive enhancement · **Pack**

Choose one of four reasoning methods for comparing alternatives or checking an answer.

Choose a method based on how you can detect a wrong answer. Self-consistency compares three independent attempts. An ensemble compares different perspectives. Tree of Thoughts explores alternatives and discards those that fail a condition. LATS explores actions with observable results, such as a test run.

## Try it on a small example

**Before** — The first plausible explanation becomes the diagnosis, and the agent spends the rest of the session defending it.

**Try this** — For a planning question, list three possible meeting times. Supply constraints that eliminate two. Ask for the surviving choice and the constraint that ruled out each alternative.

**Expected result** — A branching search leaves one feasible time. For a factual question with three different answers, the voting procedure should withhold a conclusion until there is evidence.

**Watch for this** — Agreement can repeat a shared mistake. Check the selected answer against an independent source when consequences matter. Trying several methods also consumes more context.

## How to use it

Open the linked methods and load one skill into a test chat. Use a small written record of attempts if the task spans several turns.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py reasoning-shapes`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../reasoning-shapes.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Technical guide](../../../modules/reasoning-shapes/README.md)

## What connects

- **Data flow** — Problem → candidate answers, evaluation and decision.
- **Host requirements** — A model that can read a selected skill.

## Check the result

Use one method on a known ambiguous case and check whether it flags uncertainty.

## Remove it

Unlink the selected skill.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
