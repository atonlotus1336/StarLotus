# What the kit can demonstrate

[Evidence index](EVIDENCE.md) · [Guidance comparison](LEVEL-TRIALS.md)

Start with [local tools](LOCAL-INTEGRATIONS.md) for a reversible trial. Use the
full checkout for the commands below. Each row names a behavior you can check
and the limit on what that check establishes.

| Question from the original review | What to verify | Boundary |
| --- | --- | --- |
| Do instruction packs install integrations? | The [native commands](LOCAL-INTEGRATIONS.md#try-registration-and-removal) configure a specific file and restore its original bytes. | Guidance packs still supply instructions. They cannot enforce tools. |
| Does full-kit connect register a server? | [Connect an installed copy](LOCAL-INTEGRATIONS.md#connect-an-installed-copy). Check the executable path in the config and try a mismatched project. | A bare connect creates a descriptor. Native mode requires explicit paths. |
| Are the eight adapters functional? | The bridge tests send normalized host events through all eight translators, the core and an actual stdio process. Each returns D-17 and its source hash. | A translator reports translation readiness. [Client evidence](BENCHMARKS.md) varies by host. |
| Does the core actually connect? | The demo checks the project, lists tools, queries the index, follows two edges and rejects a disconnected call after restart. | The host binds the local project. No arbitrary server launch from an event. |
| Does memory persist? | The demo closes and reopens a SQLite FTS5 store. The workflow tests also check session and scope boundaries. | Omitting the host's memory path selects an in-memory session. |
| Is a patch merely a request hash? | The workflow test obtains Git diff bytes from a worker and rechecks the changed file. An unbound request cannot earn a pass. | The output is a proposal. Merging remains a separate decision. |
| Is accounting a string echo? | The tests submit host-measured counts, reject duplicate registration and leave missing usage unknown. | The host supplies counts. No billing reconciliation. |
| Does the Cursor hook use its result? | The hook reads the manifest and authority file, checks attribution and selection, and refuses incomplete admission. | Local hook tests do not establish a search in a running editor. |
| Is memory search semantic? | Compare lexical recall to explicit LSA. The optional test recovers "engine car" from "sedan" only in a related corpus. | SQLite is the store. The default is lexical. LSA uses NumPy and has [corpus limits](LOCAL-INTEGRATIONS.md#choose-a-memory-backend). |
| Are tokens hand-supplied? | Run the tokenizer example in the [integration guide](LOCAL-INTEGRATIONS.md). A required item that exceeds the window is refused. | Counts cover supplied strings. The host can add framing. |
| Is verification only a substring check? | Submit a [complete draft](../modules/verified-execution/README.md#verify-a-complete-file) with an independent structured policy. A syntactically valid draft with a changed API is rejected. | This checks structure in one file. For executable acceptance tests use a trusted [worker](../modules/worker-transport/README.md). |
| Are graph and retrieval limited to small hand-written fixtures? | The indexed test loads 3,001 records from JSON Lines and Markdown, follows eight edges and refuses a broken path. | SQLite supports 100,000 records and up to 12 ordered predicates. Edges must be supplied. The original example scripts retain their smaller limits. |
| Do I need the personal extensions and diagrams? | Extract Essentials and run the standalone search and attach commands. Its test checks the ZIP and runs without site packages. | The full source retains optional learning decks, project checks and diagrams. The active setup guides use recipient-selected locations. |

## Repeat the checks

Use Python 3.11 or newer, Git and the [test prerequisites](DEMONSTRATIONS.md).
Run these commands from the full checkout.

[PowerShell or bash]

    python -B installer/lib/native_demo.py
    python -B -m pytest -q -rs installer/tests/test_review_gaps.py installer/tests/test_native_hosts.py installer/tests/test_local_workflow.py
    python -B -m pytest -q -rs installer/tests/test_search_budget.py installer/tests/test_cursor_adapter.py installer/tests/test_performance_runtime.py installer/tests/test_parts.py

Read the skip report. The numerical and tokenizer tests need the optional
dependencies and cached vocabulary. [Host tests](LOCAL-INTEGRATIONS.md#check-the-host-runtime)
run separately and require actual installations. A server response cannot prove
that a particular model will decide to request it.

## Live checks on December 26, 2026

One supervised Prime/OMP run on Windows admitted two Orca workers
on the T3 route with native fallback disabled. The first added a safe
division function to a disposable Python project. The second added tests.
Prime applied two proposals and verified syntax and hashes. A separate
pytest run against the integrated files passed all three tests. The two
worker files also passed three tests and four additional assertions when
assembled independently. The execution receipt recorded 506 seconds.

Earlier attempts hit memory pressure, a transport error and CPU pressure.
The successful fixture kept generated controller checkpoints outside Git
status. An earlier review ended with uncertain delivery. Its receipt remains
in the local record. The operator settled the incomplete usage accounting
before a fresh S3 review. Three subscription-backed reviewers completed the
review of `calc.py` and `test_calc.py` with zero findings. The controller
accepted the replacement and the final fixture audit found no open holds.
This verdict covers only those two files. It establishes neither a speedup
nor approval of the whole repository.

## Which claims remain open?

An approved Antigravity CLI call returned the expected project record. A live
MOA reference model and aggregator identified the same record after the driver
queried the tool. [Client evidence](BENCHMARKS.md) distinguishes model choices,
driver requests and discovery. Cursor editor confirmation is deferred.
Automatic context is opt-in for Pi and Claude Code.

The [shareable trial](INDEPENDENT-TRIAL.md) passed in isolated Windows
and WSL Linux environments on one machine. Its five checks include the
actual stdio server, a missing-result check and settings restoration.
An independent tester outside the development environment is still needed.
The historical commit cadence, perceived complexity and authorship cannot
be settled by running tests.

The [first study](BENCHMARKS.md) and [two-package study](PROJECT-TRIALS.md)
show specific tradeoffs. Neither establishes general coding gains over simple
keyword search. The latter used seeded defects, known edit locations and two
models from the same family. A broader claim would require previously unseen
tasks with independent tests and other model families. A separate
[Python API selection study](API-REPAIRS.md) measured a narrower gain over
two keyword baselines. The optional LSA variant lagged both.

## What remains open after the three reviews

The [core](../modules/orchestration-core/README.md#activation-evidence) separates
simulated activation from host evidence. A disconnected adapter cannot approve
review. Rollback changes session memory only. A live deployment still needs a
trusted host, real checks and independent verification of any external change.

The [follow-up evidence](EVIDENCE.md#follow-up-measurements) distinguishes
finding a file from improving a fix. Keep indexed retrieval optional. The
[external trial](INDEPENDENT-TRIAL.md) remains outstanding, including ordinary
unprompted tool use, independent edits and end-to-end host enforcement.
