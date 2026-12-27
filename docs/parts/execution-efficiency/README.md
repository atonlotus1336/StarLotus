# Execution Efficiency

[All parts](../README.md) · Performance and scaling · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Decide what fits before sending a request

**What it is**

Execution Efficiency is a small context planner. It works from token counts your host supplies, reserves space for an answer and selects optional material in priority order after keeping all required items.

**How it upgrades your harness**

An agent can see which documents fit and which it should defer. If the instructions and other essential material alone exceed the limit, the planner asks for a smaller task. You can use it on one request without installing the shared compute library.

<a href="../figures/execution-efficiency.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/execution-efficiency-mobile.webp">
    <img src="../figures/execution-efficiency.webp" alt="A 100-token window holds 50 tokens of policy, 30 of source text and 20 for a reply. A 40-token note does not fit." width="100%">
  </picture>
</a>

## Fit a source document beside a required policy

Suppose you have 100 tokens. Reserve 20 for the answer. The policy needs 50, so only 30 remain. A 40-token note has to wait. A 30-token source still fits.

Save the following as `budget.json` in a temporary folder. The host supplies the counts, including any overhead. A larger priority goes first among optional items. Ties keep input order.

```json
{"window":100,"reply":20,"items":[
  {"id":"policy","tokens":50,"required":true,"priority":0},
  {"id":"notes","tokens":40,"required":false,"priority":1},
  {"id":"source","tokens":30,"required":false,"priority":2}
]}
```

From the pack root, replace the sample path with your temporary file.

[PowerShell or bash]

    python -B modules/execution-efficiency/efficiency.py "../budget.json"

Expect policy and source under `include`, notes under `defer` and zero remaining. Lower the window to 60 and the request must stop. A connected client must use the plan when assembling the prompt. The tool never sends text or measures a provider's actual usage.

## Install

Use [Execution Inspector](../execution-inspector/README.md#understand) to compare actual token counts reported by your host against the budget you planned.

Choose this pack from the StarLotus checkout. From the directory containing installer, preview the project change.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part execution-efficiency

Check the project path and proposed files. Append `--apply --yes` to the same command to install. Keep the reported `pack_folder` path. From the selected pack folder, run `python -B modules/execution-efficiency/efficiency.py --self-test` with Python 3.11 or newer.

For a standalone ZIP use `python -B installer/parts.py execution-efficiency --output "../execution-efficiency.zip" --apply --yes`. Extract it and open `starlotus-parts/START.md`. Export alone leaves your host unchanged.

## Configure

Project guidance starts in `auto` when the assistant reads its instruction file. The local tool requires an explicit call. A mode change affects the rule and does not block a direct command.

Use `python -B installer/integrate.py --project "../my-project" --part execution-efficiency --mode watch` in the checkout. Review the preview, then append `--apply --yes`. Use `auto` for relevant requests, `on` for every eligible turn, `watch` to report matches, `off` to disable the rule or `reset` to inherit defaults.

## Check the result

The planner must refuse an oversized mandatory context even if dropping policy would make it fit. See the [tool instructions](../../../modules/execution-efficiency/README.md).

## Remove it

Preview `python -B installer/integrate.py --project "../my-project" --part execution-efficiency --remove`. Repeat with `--apply --yes` after checking the preview. Remove the project rule and any separate host binding. Preserve your files and recovery records.
