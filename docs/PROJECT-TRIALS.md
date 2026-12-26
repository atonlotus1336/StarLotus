# Do better notes lead to more correct repairs?

On four seeded tasks, both SQLite BM25 and the automatic selector retrieved
the two intended notes on **4 of 4** tasks. Keyword overlap retrieved both on
**2 of 4**. In the strongest follow-up all three methods still produced the
same six correct repairs. This experiment does not establish an advantage over
keyword search in completed repairs.

[All 160 trials](../modules/benchmarks/project_runs.json) ·
[Tasks and functional checks](../modules/benchmarks/project_cases.py) ·
[Runner and replay](../modules/benchmarks/projects.py) ·
[Earlier 144 trials and host evidence](BENCHMARKS.md)

## What passed

Each cell counts attempts passing all six checks out of eight, with two seeds
per task. These are four distinct defects, including two similar archive cases.
Repeated attempts are not independent projects.

| Prompt | Qwen3 model | No notes | Keyword | BM25 | Automatic | All notes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Source slots | 1.7B | 0 | 0 | 0 | 0 | 0 |
| Source slots | 4B Instruct 2507 | 0 | 0 | 1 | 0 | 0 |
| Follow-up questions | 1.7B | 0 | 0 | 0 | 0 | 0 |
| Follow-up questions | 4B Instruct 2507 | 2 | 6 | 6 | 6 | 4 |

The original prompts showed a line with a SLOT in each file. Some answers
copied the template. Of 80 attempts, 32 failed the response constraints and
one passed all checks. Seeing these failures motivated an exploratory rerun
asking two explicit questions about the required values. The follow-up had
zero invalid responses. We kept every failure, changed the prompt for every
condition and left grading unchanged. Neither model was asked to locate files
or write unrestricted patches.

**Follow-up with the 4B model**, summed across eight attempts per condition.

| Notes | Input tokens | Output tokens | Seconds |
| --- | ---: | ---: | ---: |
| None | 1,106 | 132 | 18.795 |
| Keyword | 1,350 | 128 | 21.566 |
| BM25 | 1,360 | 130 | 23.074 |
| Automatic | 1,360 | 130 | 20.636 |
| All eight | 2,126 | 134 | 25.668 |

Automatic selection used 36% fewer input tokens than all eight notes and ten
more tokens than keyword search. Timing includes prompt preparation, local
inference and index setup where applicable. It excludes warm-up, fixture
validation and grading. Caches and machine load were uncontrolled. This
does not measure billing, energy or general latency savings.

## What the tests cover

* In packaging, two archive cases change name separator handling in
  `utils.py` and prerelease mappings in `version.py`.
* In iniconfig, two cases change parser defaults in `__init__.py` and
  comment markers or multiline joining in `_parse.py`.
* Each case starts from hash-checked installed Python sources. Disposable
  copies must pass in their original state and fail with either or both faults.
  The runner inserts only two typed literals, strings up to 16 characters or
  booleans, at fixed anchors. A separate interpreter runs six project-authored
  API checks. Invalid answers count as failures.
* Each package has eight short, hand-written notes. Keyword ranks distinct
  shared words. BM25 uses index search. Automatic uses the clause selector.
  Each receives the same task request for retrieval and passes two plain notes
  to the model. The other conditions supply zero or eight. The intended pairs
  by zero-based note number are 0/7 (alpha), 3/4 (beta), 3/6 (comments) and
  5/1 (continuations). Keyword missed the second note in both parser tasks.
* Tests use installed distribution sources and seeded defects. They do not
  cover upstream issue histories, upstream test suites, repository navigation
  or autonomous editing. Both models belong to one family. The host hooks
  have separate [delivery checks](AUTOMATIC-CONTEXT.md#check-the-integration).
  This study measures the selector without the host's evidence wrapper.

## Replay without a model

Use a fresh Python 3.11 environment with SQLite FTS5. Install the pinned
packages once. No package sources, weights or private indexes ship in the data.

[PowerShell or bash]

    python -m pip install packaging==26.4 iniconfig==2.3.1
    python -B modules/benchmarks/projects.py --verify

Replay checks the source and prompt hashes, note order and trial schedule.
It regrades every saved proposal and compares the six outcomes for each
valid answer. It checks measurement ranges but cannot authenticate original
timings, model identity or token counters. The first two records predate
the style field and default to slots.

## Run another local trial

With an already installed local Ollama model, choose a new output path.
The runner uses loopback only. It writes a partial JSON Lines log alongside
the destination, and refuses to overwrite either file.

[PowerShell or bash]

    python -B modules/benchmarks/projects.py --run-local ../trial.json --model qwen3:4b-instruct-2507-q4_K_M --style questions
    python -B modules/benchmarks/projects.py --verify ../trial.json

For the other conditions use `--model qwen3:1.7b` or `--style slots` with
a different output file. Each run rotates the five methods across four
tasks and seeds 311 and 743, with temperature 0.2, a 2,048-token context
and a 64-token output limit. The saved Linux runs include runtime versions
and model digests. Fresh inference can differ.
