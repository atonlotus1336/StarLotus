# Can retrieval pick the right Python function?

StarLotus BM25 solved 23 of 30 small API replacement tasks. A word overlap
baseline solved 14. Removing common words raised that baseline to 19. The
optional LSA scorer solved 12. This result applies to choosing one function
from a fixed set. In the [earlier two-file experiment](PROJECT-TRIALS.md)
the best model tied across retrieval methods.

| Search over 559 API entries | Target in top three | Both hidden checks passed | Wins / losses against raw overlap |
| --- | ---: | ---: | ---: |
| Distinct word overlap | 14 | 14 | — |
| Overlap excluding MARM stop words | 19 | 19 | 5 / 0 |
| SQLite FTS5 BM25 | 23 | 23 | 10 / 1 |
| Local LSA, 32 dimensions | 12 | 12 | 5 / 7 |

Against filtered overlap, BM25 solved six extra tasks and missed two that
filtered overlap solved. Each comparison pairs results on the same tasks.
Top-three hits and successful repairs happened to coincide in this run.
They are counted separately.

## Reproduce the run

Use CPython 3.11.15 with SQLite FTS5 and NumPy 2.4.6 for the reference
environment. Run from the repository root. No API calls or downloads occur.

[PowerShell]

    $env:OPENBLAS_NUM_THREADS = '1'
    python -B modules/benchmarks/retrieval_study.py

[bash]

    OPENBLAS_NUM_THREADS=1 python3 -B modules/benchmarks/retrieval_study.py

Compare the corpus SHA-256 and totals with the [saved results](../modules/benchmarks/api_results.json).
Each row records the three suggestions, selected function, retrieval hit and
test outcome. Python versions can change the available functions and their
documentation. Numerical libraries can change close ranks. Compare runs
with the same corpus first.

## What was scored

The [runner and test cases](../modules/benchmarks/retrieval_study.py) collect
public callable names and docstrings from the installed Python standard
library. Examples include Unicode handling, path manipulation, URL quoting,
statistics and byte conversions. Every method receives the same names,
documentation and plain-language requests. Keyword ties use alphabetical
order. SQLite ranks matches with its own tokenizer and BM25. LSA fits one
TF-IDF projection to the documents only. All 30 queries share that fit.
No held-out answers or examples enter the index.

A repair replaces one missing unary call. For each method, a fixed selector
scans the first three suggestions in rank order, skips functions outside an
explicit set of safe operations and takes the first passing one example.
It then runs two additional input/output checks, including exact Python types.
A failed check ends that attempt. The runner never evaluates retrieved text.

The author chose the corpus sources, tasks, allowed functions and tests.
The filtered baseline was added after seeing the first comparison.
This is a small, unblinded experiment. It omits open-ended editing, locating
defects, latency and human review. It cannot show that a model writes better
patches overall. LSA underperformed both keyword baselines here. It remains
optional. An independent replication should add unseen tasks before drawing
a wider conclusion.
