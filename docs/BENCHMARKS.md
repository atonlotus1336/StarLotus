# Does StarLotus improve coding results?

The [largest paired study](PAIRED-ISSUES.md#thirty-upstream-issues) tested
GPT-OSS 120B on 30 upstream issues with three seeds. Keyword search passed
18/90 attempts and Essentials passed 16/90. Each solved seven issues at
least once. Essentials used fewer input tokens and more output tokens.
Of the edits that reached testing, 16/63 with Essentials and 12/57 with
keyword broke a previously passing check.

In [five additional cases](PAIRED-ISSUES.md#five-multi-file-reference-fixes)
the original fixes changed multiple files. Both passing proposals came
from Level 3 on a single Click issue. Each changed just one file.

## Earlier comparisons

On [two separate upstream changes](PAIRED-ISSUES.md#two-upstream-changes),
all four configurations fixed Packaging and missed Click. Essentials used
the fewest tokens. Two issues cannot establish an accuracy or cost advantage.

In a [two-task Click pilot](PAIRED-ISSUES.md#earlier-click-pilot), GPT-OSS 120B completed
zero of eight repairs across stock, keyword, Essentials and Level 3.
Five proposals could be scored against the regression checks.

The [30-task API selection study](API-REPAIRS.md) found a narrow advantage
for BM25 over keyword overlap. It used a deterministic selector. The following
study and the [two-file repairs](PROJECT-TRIALS.md) used language models.

In this small local experiment, **StarLotus and simple keyword search each
produced seven correct answers in 48 attempts**. Sending all 12 project notes
produced one. Both search methods retrieved the relevant note every time.
The measured advantage was over sending everything. There is no clear winner
between the two search methods.

These are eight short Python tasks repeated with three seeds under two prompt
conditions. The second condition was added after inspecting early failures.
Keep the two results separate when interpreting quality. This is one local
model, one small corpus and a fixed search step. It cannot establish how
often an assistant will choose the tool or improve a complete pull request.

## What changed

Each task has a short request, typed parameters and a set of unseen test
inputs. For example, an incomplete worker call must exclude both returned
and failed handlers. A repair prompt includes an incorrect expression that
subtracts only returned calls. The implementation prompt omits that line.
The [tasks and scoring rules](../modules/benchmarks/tasks.py) cover worker
accounting, search limits, token budgets, memory visibility, graph paths,
rollback settings, review flags and batch size.

Each of the following rows contains 24 attempts. Elapsed time includes
retrieval and model latency. StarLotus totals also include building and
probing a fresh index once per experiment. The median is per request,
excluding that one-time setup. A correct answer must return the right value
and Python type on every test input. Invalid outputs count as failures.

| Task | Context | Correct | Invalid | Input tokens | Output tokens | Elapsed | Median |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Repair | All notes | 1 | 0 | 12,075 | 339 | 51.53 s | 1.22 s |
| Repair | Keyword | 0 | 0 | 4,611 | 390 | 44.59 s | 1.90 s |
| Repair | StarLotus | 1 | 0 | 4,554 | 391 | 42.15 s | 1.67 s |
| Implement | All notes | 0 | 10 | 11,808 | 537 | 63.90 s | 2.19 s |
| Implement | Keyword | 7 | 6 | 4,344 | 571 | 51.04 s | 1.87 s |
| Implement | StarLotus | 6 | 4 | 4,287 | 583 | 52.04 s | 1.97 s |

- **Repair.** The model often repeated the broken line. Against all notes,
  StarLotus won one paired attempt, tied 22 and lost one. Against keyword
  search it won one and tied 23.
- **Implementation.** This exploratory follow-up tested whether the broken
  line influenced the answer. Against all notes StarLotus won six and tied 18.
  Against keyword search it won one, tied 21 and lost two. Many answers used
  syntax from another language. StarLotus passed only six attempts, all on
  the path, file size and batch tasks.
- **Resources.** Across both runs, StarLotus consumed 8,841 input tokens,
  compared with 23,883 for all notes and 8,955 for keyword search. The
  reductions were 63.0% and 1.3%. StarLotus generated 974 output tokens,
  compared with 876 and 961, respectively. Total elapsed time fell from
  115.42 to 94.18 seconds against all notes, about 18.4%. Keyword search
  took 95.63 seconds. The small gap between search methods could be noise.
  On repairs, all notes had the fastest median despite the slowest total.

Input counts include cached prefixes. Across both experiments, the server
reported 17,273 cached tokens for all notes, 5,829 for keyword search and
6,421 for StarLotus. CPU and GPU power, energy, billing and human review
time were not measured. Lower input counts alone cannot establish cost
savings. No paid provider was used. No experiment altered a user profile.

## Reproduce the results

From a full checkout with Python 3.11 or later and SQLite FTS5, replay both
[recorded runs](../modules/benchmarks/results.json) without a model or network.
The verifier rebuilds the index, calls the real MCP search server, checks
the trial order and prompt hashes, and scores every recorded expression again.
The captured durations and token counts are observations. The verifier can
check their ranges and recompute totals, but cannot authenticate the original
hardware, model responses or clock.

[PowerShell or bash]

    python -B modules/benchmarks/bench.py --verify
    python -B -m pytest -q installer/tests/test_benchmarks.py

The second command requires pytest. It checks rejection of corrupted results
and unsafe or unsupported expressions. It also checks the expected answers
against the real planner, index, worker report and session store for applicable
input combinations. Generated answers are read by a restricted expression
interpreter. They never run as Python code.

### Run fresh inference

The runner requires an existing local Ollama instance with the
`qwen3:1.7b` GGUF model installed. It connects to loopback port 11434 only,
does not pull models and refuses to overwrite an existing output or trial log.
Choose new filenames. Keep interrupted logs as partial results.

[PowerShell or bash]

    python -B modules/benchmarks/bench.py --run-local ../repair.json --mode repair
    python -B modules/benchmarks/bench.py --run-local ../implement.json --mode implement
    python -B modules/benchmarks/bench.py --verify ../repair.json
    python -B modules/benchmarks/bench.py --verify ../implement.json

The recorded run used Windows, Python 3.11.15 and Ollama 0.40.22 with
Q4_K_M weights. The model digest is in each receipt. A short warm-up precedes
each run and is excluded from the totals. All arms use independent requests,
a 2,048-token window, a 96-token output cap, temperature 0.2, structured JSON
output, thinking off and paired seeds 100, 101 and 102. The order rotates
so each condition runs first, second and third once per task. Server caching
remains enabled. Other machine activity was uncontrolled. Do not interpret
a few seconds of difference as a repeatable speed advantage.

The full-context arm receives all 12 notes in source order. The keyword arm
ranks those same notes by distinct word overlap with the unmodified request,
breaking ties by source order. StarLotus sends the same request to
`star_search` through its stdio MCP client and uses SQLite FTS5 BM25 order.
Both searches return the top two for the prompt. They use the same note text,
without extra answer hints or citation formatting. StarLotus starts a short-lived
server per search. The timer includes this cost. Only the selected context
varies within each matched task. None of these arms is a stock IDE session.

## Will the model choose to search?

In a [separate first-action test](../modules/benchmarks/hosts.json), the
same local model could request one read-only search. It requested a lookup
on **one of three project questions** and on none of three ordinary Python
questions. Its query returned the expected decision D-17 in second place.
It missed the import guide and service ownership. One project response and
one Python response reached the 96-token output limit without a completed
call. This test measures completed requests only. It does not grade the
final explanation or exercise an IDE. Six prompts are too few to estimate
the frequency of this behavior in daily use.

When correctness depends on a project decision, ask for a lookup and the
specific source. For a repeatable workflow, call the search step directly
and check its citations before passing excerpts to a model. Merely enabling
the tool leaves its use up to the assistant.

[PowerShell or bash]

    python -B modules/benchmarks/bench.py --tool-choice ../choices.json

## What works inside a host?

The [native checks](../installer/tests/test_local_integrations.py) run separately
from the model comparison. The tests use temporary profiles and the Fern fixture.
A tool call passes when the host returns decision D-17 and the input file's
SHA-256. All eight configuration routes also have a separate
[registration and removal test](../installer/tests/test_native_hosts.py).

| Host configuration | Strongest observed check | Remaining question |
| --- | --- | --- |
| Codex | App server invoked the MCP tool | Will the model choose it during coding? |
| Pi | SDK session executed the native extension | Will a normal session choose it? |
| Hermes | Registry search returned a citation. Command enforcement is unsupported. | Does search improve a complete task? |
| MOA | A live reference model and a separate aggregator both returned the cited record ID and digest prefix | The driver requested the search before calling the council |
| Claude Code | CLI received a scripted request and returned the citation | Normal project approval and model choice remain untested |
| OpenCode | CLI received a scripted request and returned the citation | Normal model choice remains untested |
| Antigravity | One approved interactive CLI search returned a project record | Repeatability and autonomous selection remain open |
| DeepSeek Harness | A dedicated profile passed three Fern checks and three installed-index checks on the first attempt | The full profile missed calls. The dedicated path uses a pinned client workaround and explicit search prompts |
| Cursor | Registration, rollback and a direct server probe | No live editor search was observed |

On December 26, 2026, a hosted MOA run used a GPT-OSS 20B reference
model and a Gemma 4 31B aggregator. Each identified the record supplied by
the driver and returned a short check value derived from that record. This
tests a two-model council, with retrieval performed by the driver.

The DeepSeek Harness run used CLI 0.1.2-alpha.4 and GPT-OSS 120B via an
existing subscription. The prompt explicitly requested a search for
`FTS5`. A stdio capture recorded discovery followed by one `star_search`
call and the record returned by the server. The model repeated the correct
ID and full digest. The temporary MCP client used a process-wide key for
duplicate server names when no harness scope was available. The original
plugin failed on an unavailable root property. This test does not qualify
the unmodified launcher or show spontaneous tool selection.

### Repeated DeepSeek Harness checks

On the same Windows machine, the full profile had nine other MCP services.
With the compatibility change in place, a staged search succeeded. One of
two installed searches succeeded. The other exited successfully without a
tool call. A subsequent Fern check using the full profile also missed the
call on both its first attempt and its one allowed retry.

The [dedicated profile](../tools/dsh/README.md) retained the same model
and provider and registered only StarLotus over MCP. After an initial Fern
smoke test, the following series ran with retries disabled.

| Search | Expected first hit | First-attempt passes |
| --- | --- | --- |
| Public Fern example, `spreadsheets` | D-17 | 3 of 3 |
| Existing project index, `FTS5`, with its matching installed reader | guide-1 | 3 of 3 |

Each pass required one matching server call and the correct ID and full
SHA-256 in the answer. The project index required its own reader. The
public reader rejected that snapshot before contacting a model. The rows
cover two repeated prompts on one machine. They do not estimate reliability
for arbitrary tasks or isolate which profile setting changed the outcome.

The Claude Code and OpenCode checks use a local scripted endpoint that asks
for one read-only tool. Its token fields are placeholders excluded from all
measurements above. They establish the route through the clients, with no
claim about model judgment. See the [runtime setup](LOCAL-INTEGRATIONS.md#check-the-host-runtime)
for opt-in variables. Each test skips when its host is unavailable.

## What evidence would change the conclusion?

Use unseen repository issues, the same starting commit and the same assistant
version in paired sessions. Give both arms equal permissions, time and tool
budgets, allowing ordinary search in both. Rotate the order and use fresh
profiles. Record actual tool selection, independent acceptance tests, regressions,
human review time, total tokens including retries and elapsed time. Report
timeouts and setup failures. Repeat across models and repositories before
claiming that the integration improves day-to-day development.

## Host boundaries

Hermes and hosted MOA registry tests check dispatch and a citation.
Command enforcement is unsupported on that path. An advisory finding requires
a separate host hook that prevents the action. Discovery, scripted providers,
tool registration and a passing offline contract each leave spontaneous model
selection and successful autonomous repairs unmeasured. See [matched guard
outcomes](PAIRED-ISSUES.md#guard-only-regression-audit).

## Voluntary tool selection on Fern

The [local probe](../modules/marm/tool_calls.py) offers a single read-only
`star_search` tool. Eight project questions alternate with eight general
questions. Each starts a fresh conversation without instructions to call a
tool. The second run changes only the tool description to name the project,
decision log and service ownership. It was added after observing the first
run. This is exploratory and uses the same questions twice.

On December 26, 2026, Windows Ollama 0.40.22 served `qwen3:1.7b`, digest
`8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7`.
Both runs used seed 410, temperature zero, thinking disabled, a 2,048-token
context and a 96-token generation cap. All 32 requests returned.

| Description and questions | Valid calls | No call, completed | Capped | Input / output tokens | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Generic, project | 0 | 3 | 5 | 1,216 / 591 | 94.85 |
| Generic, general | 0 | 6 | 2 | 1,193 / 301 | 48.71 |
| Fern, project | 3 | 2 | 3 | 1,296 / 486 | 44.86 |
| Fern, general | 0 | 7 | 1 | 1,273 / 309 | 28.89 |

Project questions 3, 5 and 7 triggered calls with the Fern description.
After reviewing the proposed queries, we checked them separately against
the [sample](../modules/marm/example.json). The export decision D-17 ranked
third for `Fern team export format decision`, second for `Fern project decision CSV`
and first for `What did we record about formats familiar to spreadsheet users?`.
All three found the decision in the first three results. Taking only the first
hit would miss two of them.

[PowerShell or bash] With the named local weights already installed, run

    python -I -S -B modules/marm/tool_calls.py qwen3:1.7b ../generic.jsonl
    python -I -S -B modules/marm/tool_calls.py qwen3:1.7b ../fern.jsonl --scoped

The probe writes a new file containing the settings, prompts, raw replies,
timings and validated proposals. The parser accepts Ollama objects or one
OpenAI-style choice with JSON arguments. It rejects duplicate keys, multiple
calls, unknown functions, truncated results and invalid query bounds. It never
dispatches model requests. A host must decide whether to pass a normalized
proposal to the project-bound server.

These are operator-reported model calls. Timing includes local load and
contention. The model never received the results. No completed answers,
ordinary host sessions, developer time or code edits were scored. The second
description is specific to the sample. Its use on unrelated projects would
misrepresent the collection.
