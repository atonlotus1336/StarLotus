# Can retrieval help an assistant find and repair a bug?

Two experiments measure different steps. The history study asks whether search brings a changed file into the first three results. The bounded repair trial asks a model to choose a file and function and write a working change. A search hit does not guarantee a repair.

## Finding a file in real projects

Across 90 historical changes, indexed search found a modified file in the first three results 70 times. Among the next 30 older changes it found 22. Those 30 changes were held out from the earlier comparison. No ranking parameters changed between sets.

| Project | Earlier 30, keyword / weighted / indexed | Next 10, keyword / weighted / indexed |
| --- | ---: | ---: |
| Click | 25 / 27 / 27 | 7 / 7 / 7 |
| packaging | 17 / 17 / 22 | 4 / 5 / 8 |
| pytest | 17 / 17 / 21 | 5 / 5 / 7 |
| All | 59 / 61 / 70 | 16 / 17 / 22 |

On the additional set, indexed search gained six hits over keyword search without losing one. Against weighted search it gained six and lost one. At rank one, the counts were 7, 8 and 14. At five results, every method scored 24. The advantage depends on the number of results inspected. Click tied at three. This is evidence for a short file list in these projects.

The [history runner](../modules/benchmarks/history.py) starts at three pinned revisions. For each project it takes the first 40 eligible changes in first-parent order from at most 300 commits. It searches Python files under `src/` from the first parent. The query is the normalized change title, using the first body line for merge titles. It filters by title, query length and whether an existing Python file was modified. The label comes from the corresponding Git diff. Title clues may make this easier than an open issue. This measures file location only. No model saw a patch or executed upstream code.

Keyword counts distinct shared terms. Weighted search discounts terms common across files. StarLotus uses its SQLite FTS5 index. All methods use the same normalized source and filename tokens. The original 90 per-change rankings matched the earlier run exactly. These are fixed historical samples from the same three projects. They offer no estimate of a developer's time savings.

[PowerShell or bash] To reproduce from the StarLotus checkout, use Git and Python 3.11 or later with SQLite FTS5. The three bare clones require network access once. Supply existing full mirrors under the same names to stay offline. Use a fresh output filename.

    mkdir ../history-mirrors
    git clone --bare --no-tags https://github.com/pallets/click.git ../history-mirrors/history-click.git
    git clone --bare --no-tags https://github.com/pypa/packaging.git ../history-mirrors/history-packaging.git
    git clone --bare --no-tags https://github.com/pytest-dev/pytest.git ../history-mirrors/history-pytest.git
    python -I -S -B modules/benchmarks/history.py ../history-mirrors --save ../rankings.json

The two ranking digests below cover ordered queries, revisions, file maps, target files and ranked candidates. Save the runtime and Git versions with any differences.

- Original 90 `521e4eaf1107684979ab4029f7a90febefae5cfd3c90b854e89eb28c8e49bbe6`
- Additional 30 `ed22fde07f8d8fa93d524acda1f3b61ad416e9381d875b4e866dbbfe39d87672`

## Bounded repair trial

Six functions in three files make up each project. The [fixtures](../modules/benchmarks/repair_cases.json) describe a storefront, a media pipeline and a weather station, with four seeded problems apiece. Each task starts from a clean project with one defect. The model sees a symptom and all three files rendered as Python. It gets no target filename, marked line, menu of patches, reference answer or test inputs. It picks the file, function and new return expression on its own.

Two local models each tried all 12 issues with four inputs, for 96 initial attempts. The order rotated by issue. No-note prompts show only the symptom and source. Keyword takes the two highest word-overlap requirements. Both StarLotus runs call the existing [behavior selector](AUTOMATIC-CONTEXT.md#find-a-behavior-to-test) with a limit of two or one. All three search methods use the same six project-specific requirements. These curated notes can reveal the rule needed for a repair. The two StarLotus prompts were identical on eight of the twelve tasks.

| Context | Correct file and function / 24 | Qwen3 1.7B passed / 12 | Gemma 3 4B passed / 12 | Unchanged / 24 | Invalid / 24 | New failures / 24 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Source only | 14 | 0 | 0 | 19 | 2 | 3 |
| Keyword | 17 | 0 | 3 | 19 | 1 | 1 |
| Behavior, up to two | 17 | 0 | 1 | 17 | 4 | 2 |
| Behavior, one | 18 | 0 | 2 | 16 | 3 | 3 |

Location credit counts a valid file and function selection even when the expression is invalid. A new failure means at least one previously passing check broke. These columns overlap. Across the twelve starting projects, 27 checks failed and 253 passed. The 70 distinct input checks repeat across different defects. A repair must pass **every** check for its project, including control functions. Invalid proposals, timeouts and unchanged expressions stay in the denominator. The harness interprets a small grammar of integer arithmetic and comparisons. It never evaluates arbitrary code. Valid Python outside the grammar can be rejected.

The one-example setting removed an extra audio-block note and other extra records. It also lost the correct delivery requirement when a priority note ranked first. With one example, Gemma solved wind conversion and audio sampling. Keyword solved delivery, audio sampling and retention. The one-example run used 5,089 input tokens versus 5,687 for keyword and 5,280 for two examples, across both models. The primary results give no reason to change retrieval defaults.

## Exploratory retry

In 71 attempts, the model returned a syntax tree identical to the selected function's existing expression. After inspecting this failure pattern, we gave those proposals exactly one more attempt. The prompt included the previous answer and said that the expression had not changed. It included no test result, correct location or expected value. All other attempts kept their original score. This is a post-hoc experiment with unequal extra compute.

| Context | Extra requests | Extra passing edits | Retries that broke a previously passing check | Total passed / 24 |
| --- | ---: | ---: | ---: | ---: |
| Source only | 19 | 2 | 10 | 2 |
| Keyword | 19 | 6 | 4 | 9 |
| Behavior, up to two | 17 | 7 | 4 | 8 |
| Behavior, one | 16 | 6 | 2 | 8 |

One retry recovered 21 answers, but 20 retries introduced a new failure. Keep failed edits out of the working project. Comparing final case IDs also matters. With one behavior example, Gemma gained wind conversion relative to keyword and lost delivery and buffer readiness. Qwen gained retention and lost delivery. The one-example condition used 9,657 input tokens with retries versus 11,600 for keyword. This trade-off is specific to the prompts and models tested. Keyword had the most passing outcomes in both rounds.

## Check the evidence

[PowerShell or bash] From the full checkout, run the first command for a Python-only replay. The second uses Node.js 20 or later for a separate scoring implementation. Neither requires credentials, a model or a network.

    python -I -S -B modules/benchmarks/repair_trial.py
    node modules/benchmarks/check_repairs.mjs

The [Python replay](../modules/benchmarks/repair_trial.py) rebuilds the indexes, reconstructs the prompts, checks the capture order and recomputes the results from the [Qwen](../modules/benchmarks/repair-qwen.jsonl), [Gemma](../modules/benchmarks/repair-gemma.jsonl) and [retry](../modules/benchmarks/repair-retries.jsonl) responses. The headers record weight digests, runtime versions, seed 410, temperature zero, 2,048 context tokens and an 80-token output limit. Each local request had a 120-second deadline. Model identities are reported by the local runtime. The stored results came from local Windows runs on December 26, 2026. Replaying a file cannot authenticate an inference server.

The [JavaScript checker](../modules/benchmarks/check_repairs.mjs) implements a separate arithmetic parser for these captures. It also probes initially passing edits and recovered edits over integers 0 through 10,000, starting at -100 for temperature and 1 for record numbers. All 27 passing outcomes agreed with the reference expressions on that wider input range. The [workflow](../.github/workflows/repair-replay.yml) compares passing case IDs between both implementations on Ubuntu and Windows when relevant changes reach main. These self-checks do not constitute outside developer validation.

[PowerShell or bash] For a fresh run with a locally installed model on the default Ollama port, use new filenames. The second command captures the optional follow-up. Repeat with `gemma3:4b` using separate files. Inputs never include the test arrays. Results may vary with the model build, machine or runtime.

    python -I -S -B modules/benchmarks/repair_trial.py --capture qwen3:1.7b --output ../first.jsonl
    python -I -S -B modules/benchmarks/repair_trial.py --capture qwen3:1.7b --retry-from ../first.jsonl --output ../second.jsonl

This benchmark tests bounded autonomous edits in small synthetic projects. It provides no evidence about open-ended repository exploration, repeated tool use or human review time. For real bugs with a known function, see the [upstream test results](REPAIR-DECISIONS.md#six-upstream-bugs). For an outside evaluation use the [independent trial](INDEPENDENT-TRIAL.md#evaluate-a-repair).

## Extension with 120 additional changes

[PowerShell or bash] After cloning the same mirrors, run this from the repository root.

    python -I -S -B modules/benchmarks/history.py ../history-mirrors --extended --save ../extended.json

The extension takes eligible positions 41 through 80 per project in the same
fixed order. It uses the unchanged ranking functions and inclusion criteria.
Windows and WSL produced byte-identical results, including the two earlier digests.
The new ranking digest is `eff5c9ab90a04f4983bf4d9ef3ea359dfaf0404141ea9c98b8b2308a86ecd3a2`.

| At least one changed file in top three | Keyword | Weighted | StarLotus | Wins / losses vs keyword |
| --- | ---: | ---: | ---: | ---: |
| Click | 33 | 34 | 34 | 3 / 2 |
| Packaging | 32 | 33 | 36 | 4 / 0 |
| pytest | 26 | 28 | 37 | 12 / 1 |
| Total out of 120 | 91 | 95 | 107 | 19 / 3 |

At rank one the counts were 60, 62 and 72. At five they were 106, 105 and 114.
The gain over keyword at three was 16 changes, 11 from pytest alone. The kit
also lost three pairs against weighted search. These are additional changes
from familiar projects with retrospective titles. They do not establish repair
success, prospective issue performance or an advantage on a new project.
