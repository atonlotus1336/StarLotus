# Execution Efficiency

[Understand](../../docs/parts/execution-efficiency/README.md#understand) · [Install](../../docs/parts/execution-efficiency/README.md#install) · [Configure](../../docs/parts/execution-efficiency/README.md#configure)

[Count the actual item text](../../docs/LOCAL-INTEGRATIONS.md#count-real-input-tokens)
with `efficiency.py budget.json --encoding o200k_base --benchmark 20` and the optional tiktoken package.
The median measures local planning time. It excludes model execution and chat formatting.

<a href="../../docs/parts/figures/execution-efficiency.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../../docs/parts/figures/execution-efficiency-mobile.webp">
    <img src="../../docs/parts/figures/execution-efficiency.webp" alt="A 100-token window holds 50 tokens of policy, 30 of source text and 20 for a reply. A 40-token note does not fit." width="100%">
  </picture>
</a>

Fit high-priority context and a reply into a known budget. From the selected pack folder, run `python -B modules/execution-efficiency/efficiency.py --self-test` with Python 3.11 or newer.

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
