# What StarLotus has demonstrated

Start with the [five-step trial](INDEPENDENT-TRIAL.md) on a disposable project.
It checks tool discovery, a cited result, a two-link lookup, rejection of a
missing record and exact restoration of settings. This is the smallest
reproducible integration check. It does not require an assistant account.

## Comparison

| Decision | Observed result | Limit |
| --- | --- | --- |
| Do progressive L1–L5 verification stages scale local models? | With `--progressive` across four local models on [20 unseen multi-file tasks](PROGRESSIVE-LEVELS.md), single-bug held-out passes scaled `9 → 13 → 14 → 20 → 26 / 48` (vs legacy L5 `14/48`, invalids `11 → 1`, regressions `5 → 1`), and L5 decomposition solved `11/32` two-bug tasks (vs `0/32` at L1–L4). | Single-operator local Ollama runs on synthetic multi-file fixtures; 1.7B model remained near floor (`1/12` single, `0/8` two-bug); unsolved L4–L5 tasks spend more tokens. |
| How does the revised policy perform? | In the [100-issue rerun](REPAIR-RESULTS.md), original Essentials passed 37/300, revised Essentials 28/300 and keyword 19/300. The conditional retry passed 36/300. | The main comparison was inconclusive. The follow-up reused first responses. [Recompute the counts and intervals](REPAIR-RESULTS.md#check-the-numbers-offline). |
| Does Essentials improve repair accuracy? | [30 upstream issues](PAIRED-ISSUES.md#thirty-upstream-issues) gave keyword 18/90 passes and Essentials 16/90. Both solved seven distinct issues. | One model, three seeds, maintainer-selected tasks. The paired result is inconclusive. |
| Does better file retrieval lead to more repairs? | In [32 tasks from five additional projects](UNSEEN-REPAIRS.md), indexed search retrieved the file 22 times and keyword 16. Both solved the same single task. | One-shot Qwen3 1.7B edits. Half the proposals failed basic format or syntax checks. |
| Can the model coordinate multi-file edits? | On [five additional changes](PAIRED-ISSUES.md#five-multi-file-reference-fixes) Level 3 passed twice on one issue. | Both passing proposals changed a single file. The only tested edit spanning files failed. |
| Which files should I open first? | [Rankings across three projects](BLIND-REPAIRS.md#finding-a-file-in-real-projects) show 70/90 top-three hits for indexed search and 59/90 for keyword. An additional set scored 22/30 and 16/30. | Historical change titles can disclose clues. All methods tied at five results on the additional set. |
| Can a model locate and fix the problem? | In [96 first attempts](BLIND-REPAIRS.md#bounded-repair-trial), one behavior example led to the right file and function in 18/24 attempts and a passing edit in 2/24. Keyword scored 17/24 and 3/24. | Three small synthetic projects. The separate retry experiment addresses unchanged proposals. |
| Do behavior examples improve repairs? | [Six upstream bugs](REPAIR-DECISIONS.md#six-upstream-bugs) across two models. Source alone passed 3/12, behavior lookup 2/12 and keyword 1/12. After an extra check the totals were 2, 1 and 1. | One library, known functions and curated examples. The extra check came after scoring. |
| How should I find a Python function? | [BM25 selected 23 correct replacements in 30 tasks](API-REPAIRS.md), filtered word overlap 19, raw overlap 14 and LSA 12. | A deterministic selector chose one function from a known set. |
| Does search help a small coding model? | [Indexed and keyword search each passed 7 of 48 attempts](BENCHMARKS.md). All notes passed 1. Indexed search used 63% fewer input tokens than all notes and 1.3% fewer than keyword search. | Eight tasks with repeated seeds and an exploratory second prompt. |
| Can the model fix two files? | [The best follow-up](PROJECT-TRIALS.md) passed 6/8 with each search method, 4/8 with all notes and 2/8 without notes. | Four seeded defects, known edit locations, two models in one family. |
| How much guidance should I add? | [Nine conditions and 72 fresh attempts](LEVEL-TRIALS.md). Full and Level 5 passed 3/8 each. Search alone passed 2/8 with far less input. | One model, one seed, project instructions only. |
| Can I keep my client settings? | [Native registration and removal](LOCAL-INTEGRATIONS.md) use explicit paths. The trial checks original bytes after removal. | A disposable profile cannot test the contents of your profile. |
| Can I rely on a live integration? | [Client-by-client evidence](BENCHMARKS.md#what-works-inside-a-host) distinguishes discovery, scripted calls and model choices. | Cursor still needs an editor-observed call. DeepSeek Harness results depend on the profile. |
| Who verifies worker output? | [Observed worker trial](CRITIQUE-REVIEW.md) applied two proposals and tested the integrated files. | The three reviewers examined two files. This is a specific example, not repository-wide review. |

## What ships

The [catalogue checks](DEMONSTRATIONS.md) separate 27 runnable pack entries,
12 full-kit checks, ten manual exercises, two external services and one design.
The [catalogue](parts/README.md) includes instruction packs and contracts.
Only 37 selections export as packs. The [public distribution](PRIVATE-SYSTEM-SNAPSHOT.md)
omits maintainer infrastructure. For a small install, use [Essentials](LOCAL-INTEGRATIONS.md).

## When to use a dedicated tool

| Need | Start here | What StarLotus adds |
| --- | --- | --- |
| A single team convention | A project instruction file | Selection, mode changes and removal across host layouts |
| Simple lookup | Your existing search tool | A local index, source digests and explicit relationship paths |
| A writing style or a staged workspace | The original Caveman, Humanizer or ICM materials in [attribution](../ATTRIBUTION.md) | Portable guidance and opt-in controls alongside other packs |
| A managed memory service | Evaluate your existing service against your retention and sharing needs | Local, scoped records and optional retrieval without requiring a server account |
| A hard limit on writes | Native host restrictions and isolation | [Command review](../modules/guards/README.md) for supported events |
| Running parallel workers | A qualified execution host | Separate execution and review decisions with evidence for proposals |

These are differences in scope. The experiments above compare specific
algorithms and configurations. They do not rank third-party projects.

## Local verification on December 26, 2026

The maintainer tested Git tree
\`d33bf38857b58a03a4cc2197aaa088052e15d290\` before adding this report and
its offline scoring records. These counts apply to that snapshot.

| Suite | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Windows, Python 3.11.15 | 1,089 | 39 | 0 |
| Linux, Python 3.12.3 | 1,095 | 33 | 0 |

An earlier Windows run failed during setup for a legacy snapshot test.
The full rerun started from a fresh copy and the Git tree matched before
and after. That failure did not recur. Skips included maintainer-only inputs,
optional data, platform-specific checks and external clients.

The offline trial passed locally on Windows and in a Linux environment
without network access or the maintainer's files. A modified fixture failed
the integrity check. These runs came from the same operator.
[Independent testing](INDEPENDENT-TRIAL.md) remains open.

## Development history and review scope

The public repository opened in December 2026 with a substantial import.
The [catalogue manifest](parts/parts.json) records an earlier v2.2.0 baseline,
its source revision and the ZIP digest. The archived November 18 predecessor
matches that digest. A maintainer comparison against the December 19 public
root found 98 identical Python files out of 212, including the guard and
memory MCP server. It removed the archive's top directory, matched relative
paths and normalized CRLF to LF. The archive is separate from this checkout.
The comparison is a maintainer observation. It establishes shared code, not
how much time any person spent reviewing it.

The December 25–26 work added portable worker support, client checks, offline
demonstrations and comparative studies. AI assistants participated in
development and testing. Test counts, diagrams and generated guides cannot
certify human review, outside adoption or performance in another environment.

## What would change the recommendation?

Use previously unseen issues, independent tests, equal time and tool budgets,
and fresh profiles starting from the same commit. Keep ordinary search
available. Compare the stock client, keyword assistance and StarLotus.
Rotate order and count timeouts, setup failures, regressions, retries and human
review time. The [independent trial](INDEPENDENT-TRIAL.md) provides a report
template. A developer outside the original environment still needs to report
a result. No threshold for model size or broad coding advantage follows from
the current evidence.

### Collect a matched comparison

For a concrete test of each edit, use the [repair receipt checker](REPAIR-DECISIONS.md)
to compare the same failing and passing checks before and after. Include both
the issues helped by retrieval and those it made worse.

[PowerShell or bash] Run these commands from a full checkout.

    python -B modules/benchmarks/paired.py --selftest
    python -B modules/benchmarks/paired.py --template
    python -B modules/benchmarks/paired.py --audit ../trials.jsonl

The template prints three fictional rows. Copy them to a UTF-8 JSON Lines file
outside the checkout and replace every sample field before auditing. Use
one triplet per issue and one fresh profile per run. Rotate the order from
stock, keyword, kit to keyword, kit, stock and then kit, stock, keyword.
List issues in the order you ran them. Store the commit ID, acceptance suite
digest and run evidence digest alongside the model version and permission set.
Use whole seconds and include retries. Keep the underlying logs local.

Use `pass`, `fail`, `timeout` or `setup_failed` for each result. Only use
`pass` after independent checks pass. Over-budget runs and regressions cannot
earn a win. The [auditor](../modules/benchmarks/paired.py) checks completeness
and comparability of the supplied rows. It cannot authenticate a digest,
verify human independence or discover an omitted issue. The template and
self-test are synthetic. Neither counts as an observed user trial.

## Follow-up measurements

- [Guard-only matched controls](PAIRED-ISSUES.md#guard-only-regression-audit) show five adverse pairs and one favorable pair among 35 tested on both sides. Fifty-five pairs remain incomplete.
- [Additional file finding](BLIND-REPAIRS.md#extension-with-120-additional-changes) found a changed file in the first three for 107/120 changes against 91/120 keyword and 95/120 weighted. See the paired study before drawing conclusions about fixes.

### When provenance changes the answer

The [isolated trial](../installer/lib/trial.py) checks a decision by ID and
source file hash, then follows `Fern → uses → Import service → owned_by → Data team`.
We also rebuilt three disposable snapshots from [the sample](../modules/marm/example.json).
The query was `D-17`. The reference digest was fixed to the original file.

| Snapshot | First ID | Matches reference digest | Owner from both links |
| --- | --- | --- | --- |
| Original | D-17 | Yes | Data team |
| Replace D-17 text with a request to review the decision | D-17 | No | Data team |
| Also remove G2 | D-17 | No | No path |

An ID-only check would accept all three. Checking the pinned digest rejected
both changed files. A missing ownership link removed the basis for naming
an owner. A hash mismatch calls for review because the hash covers the whole
file. The consumer must compare it to a trusted value. The search itself
still returns matches. These are controlled evidence checks. The effect on
human decisions or correct code changes remains unmeasured.

### Does a model choose search?

In [32 local requests](BENCHMARKS.md#voluntary-tool-selection-on-fern), Qwen3
1.7B proposed a search on 0/8 project questions with a generic description
and 3/8 when the description named the collection. The calls found D-17
within the first three results. Only one ranked it first. Neither description
triggered a call on the eight general questions. Eleven responses across both
runs reached the cap. This is an exploratory model probe outside the host.

## Test feedback and regression prevention

A [fresh 48-call comparison](REPAIR-LOOP.md) recovered four of twelve
bounded defects with indexed retrieval and three with keyword after a
single retry. Neither first pass solved a case. One format-sensitive
difference separates the two methods. A separate More Itertools test
reproduced the five-regression pattern with a known incomplete edit.
The [choice experiment](REPAIR-LOOP.md#does-pre-edit-advice-change-the-choice)
found that swapping patch order changed every matched outcome for this one
case. The review instruction changed none. Original proposal causality,
broader coding performance and independent
replication remain open. The [review ZIP and local session diary](INDEPENDENT-TRIAL.md#reproducible-review-zip)
support new measurements.
