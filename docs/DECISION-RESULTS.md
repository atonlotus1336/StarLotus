# Did search change the first file a model chose?

Essentials changed 19 of 60 choices relative to keyword search. Eight changes found an upstream target, six lost one and five left correctness unchanged. The estimated difference was **+3.33 percentage points**, with a paired 95% interval of **−11.67 to +20.00**. This does not establish a consistent advantage. Keep source context optional and check the edit.

| Measure | Stock | Keyword | Essentials |
|---|---:|---:|---:|
| Supplement included a target (30 issues) | No supplement | 18 | 24 |
| GPT-OSS 120B correct (30) | 18 | 22 | 22 |
| Gemma 4 31B correct (30) | 21 | 23 | 25 |
| All correct choices (60) | 39 | 45 | 47 |
| Invalid choices included as misses | 2 | 3 | 2 |
| Accepted for possible testing (60) | 25 | 27 | 29 |
| Requests | 118 | 117 | 118 |
| Prompt and output tokens | 143,925 | 178,820 | 184,692 |
| Summed request seconds | 59.39 | 58.53 | 63.78 |

Against stock, 19 choices changed with nine wins and one loss. Against keyword, both models gained on [virtualenv](https://github.com/pypa/virtualenv/issues/3450), [gcsfs](https://github.com/fsspec/gcsfs/issues/1122) and [huggingface_hub](https://github.com/huggingface/huggingface_hub/issues/5329). Both lost on [pypdf](https://github.com/py-pdf/pypdf/issues/4480). Net choices improved in three repositories, fell in three and tied in five. The comparison combines ranking, excerpt selection and presentation. It cannot isolate the effect of citations. Concurrent requests overlap. Times exclude indexing and human review. Subscription usage gives no per-request price.

## What passed?

Only six issues had usable isolated upstream checks. Each had two model attempts per condition. In each column, 48 other attempts lack grades.

| Outcome on the 12 eligible attempts | Stock | Keyword | Essentials |
|---|---:|---:|---:|
| Passed | 1 | 1 | 1 |
| Regression | 1 | 1 | 3 |
| Still failed | 4 | 6 | 2 |
| No accepted patch | 6 | 4 | 6 |

All passes were Gemma on [pytest logging](https://github.com/pytest-dev/pytest/issues/15237). Both extra regressions came from [astroid](https://github.com/pylint-dev/astroid/issues/3366). Essentials led both models to `scoped_nodes.py` while the upstream edit changed `brain_typing.py`. There is no demonstrated repair gain.

For grading, a changed test module had to fail on the parent and pass with the reference source. Parent controls had to pass on both. We ran isolated pytest modules with the required fixtures, including the parent pluggy configuration and a pytest build version stub with pytester enabled. These checks cover a subset of behavior. Other cases lacked suitable controls, a distinguishing test, fixtures, dependencies or a working reference. No inference about complete repository test suites is possible.

## Scope and limits

The [protocol](DECISION-PROTOCOL.md) and [reader](../modules/marm/workspace.py) were frozen in local commit `09548d5` before selection. We screened recorded evaluations by issue URL and revisions and enrolled 30 newly evaluated Python reports across 11 repositories. Screening metadata existed earlier. Training exposure is unknown. Six associations used an explicit issue reference. For 24 we inferred the link from the subject, change and issue closure within ten seconds. Those associations deserve independent review. We excluded ambiguous cases during screening, limited inventories to 5–300 Python files outside tests and vendored directories, and favored small changes. This is a curated sample. The separate [multilingual study](PROSPECTIVE-RETRY.md) received no entries from it.

All arms saw the title, source file list and the best matching line from each of up to 14 files in tree order. Stock is this scripted literal search. It does not represent an interactive IDE. Keyword ranked by summed distinct term matches per line. Essentials used the workspace reader. Each supplement allowed up to three hits and 4,096 bytes. The first decision counted if it named any implementation file changed upstream. An alternative valid fix could score a miss.

The second request showed one source window around the chosen anchor, up to 28 lines before and 63 after, bounded to 9,000 characters of numbered lines. It allowed one contiguous edit of up to 20 existing lines with at most 32 replacement lines and 2,400 characters. Imports were protected. No model saw the upstream fix, grades or a retry. We resampled whole issues with both models together 10,000 times with seed 107.

## Verify the evidence

[Either] From this checkout, check the [recorded outcomes](decision-outcomes.json), request counts, paired results and interval offline.

    python -I -B -S modules/benchmarks/decision_audit.py

[Either] With a trusted local Git clone containing both revisions, reproduce the target list, search results and all six first-request hashes for an issue. The command uses a temporary index. It does not switch branches, execute upstream code or call a model.

    python -I -B -S modules/benchmarks/decision_audit.py --issue https://github.com/pytest-dev/pytest/issues/15237 --upstream ../pytest

This check matched all 30 parent trees. Two systems also rebuilt inputs and graded the same recorded replies with matching outcomes. Only one generated replies. The public record omits raw replies and local run logs. Hashes cannot authenticate provider execution or independently establish patch grades. Outside replication and [ordinary session evidence](REPAIR-WORKFLOW.md#measure-ordinary-work) remain open.
