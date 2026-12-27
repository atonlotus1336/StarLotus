# Try StarLotus before installing

Use the full checkout or extracted StarLotus client. Start in the folder
containing `installer`. You can check local behavior without changing an
assistant profile, creating an account or using a model. Run only a trusted
copy. The checks execute local Python code under your account.

## Start with one question

Who owns the service used by Fern? In the [MARM sample](parts/marm/README.md)
the answer needs two records. The demo asks once with both records and again
after removing G2 from a temporary copy. It should identify the Data team
first and return no match on the second attempt.

Use Python 3.11 or newer. This first example uses the standard library.

[PowerShell or bash]

    python -B installer/lib/demo_cases.py marm

Try a second part by adding its ID. The following commands list the catalog
and test the same evidence chain through two different tools.

[PowerShell or bash]

    python -B installer/lib/demo_cases.py --list
    python -B installer/lib/demo_cases.py marm knowledge-graph

## Run the full catalog

Use Git, a Python build with SQLite FTS5, and a fresh virtual environment.
Installing dependencies can require network access. The checks use local
fixtures. Some checks use loopback or local subprocesses. The worker demo
runs a fixed script inside a disposable Git worktree. It provides no OS
sandbox. Review [the worker guide](../modules/worker-transport/COMPONENTS.md)
before applying its example to real tasks.

[PowerShell or bash]

    python -m pip install "pytest>=8,<9" "jsonschema>=4.23,<5" "PyYAML>=6,<7" "rfc8785>=0.1,<1"
    python -B installer/lib/demo_cases.py --all --report ../star-results.json

Choose a new report name each time. The command refuses to overwrite a file.
To troubleshoot a failure, select the part and use `--verbose`. Diagnostic
output can contain local paths. Review it before sharing.

[PowerShell or bash]

    python -B installer/lib/demo_cases.py worker-transport --verbose
    python -B installer/lib/demo_cases.py review goalposts protocol
    python -B installer/lib/demo_cases.py installer messaging practice-loop

## Read the results

| Result | What you learned |
| --- | --- |
| local-pass, pack | A fixture or self-test ran against a newly assembled, extracted pack and its dependencies. |
| local-pass, kit | A core, installer or integration check passed using the full client. |
| manual | Open the linked card, try the suggested input and compare it with the acceptance condition. |
| external | The feature depends on a separate service or reviewer host. |
| design | The catalog contains a design reference. |
| failed | An export, dependency, subprocess, check or result validation failed. |

The current [catalog](parts/README.md) covers 27 runnable pack entries,
12 full-kit checks, 10 manual exercises, two external services and one design.
All 37 available pack selections are rebuilt and their packaged hashes checked
during a full run. Exporting a guide does not complete its exercise.

A report records the catalog hash, Python version, platform, part IDs,
scope, local observations, acceptance conditions, guide paths and applicable
ZIP digests. Compare the same part IDs and hashes when repeating a run.
A change in a local check, test fixture or interpreter can also affect results.
Keep your exact source revision or distribution checksum with the report.

Exit code 0 means at least one local check passed with no failures. Exit 1
signals a failed check. Exit 2 means the request was invalid or the selection
contained no runnable checks. Listing the catalog exits successfully.
A failed part stays in the report while later parts run.

## What remains to be checked

Every row keeps `host_verified` false. A local pass covers the stated example.
The broader acceptance condition may require a host or human review.

- The practice loop uses simulated classifier replies to exercise parser
  fallback and quarantine. It makes no claim about a model's accuracy.
- Messaging parses fixture messages. It never sends a real message.
- Prime and Orca exercise contracts and permissions. The adapter check
  covers three reference translations. Live deployments require independent
  verification, including the host's actual permissions and delivery.
- The worker example proves a single approved local edit, replay refusal and
  read-only MCP reporting. It never imports or merges the edit.
- The RAG service, Herdr reviewer and ontology design retain their own
  [catalog requirements](parts/README.md).

For manual entries, use the scenario printed by the runner and the card's
**Check the result** section. Record the observed response and any unexpected
side effects separately. For example, the ICM exercise should flag PDF as
unverified and leave the sample draft untouched.

## Repeat the CI checks locally

[PowerShell or bash] In a clean Python 3.12 virtual environment from the checkout root, run

    python -m pip install -r requirements-test.txt
    python -B tools/check-public-guides.py
    python -B -m pytest -q -rs --junitxml=results.xml installer/tests system/tests
    python -B tools/host-coverage.py results.xml coverage.json

The [test dependencies](../requirements-test.txt) cover the default automation.
The test manifest includes NumPy and the MCP client. For the optional token
count test install `tiktoken`, cache the `o200k_base` vocabulary, then set
`STARLOTUS_TEST_TOKENIZER=1` in the test process. See [runtime prerequisites](LOCAL-INTEGRATIONS.md)
for opt-in host tests. Inspect
skip reasons and host evidence in `coverage.json`. A missing host leaves its
live checks unverified. Keep the raw XML private because failures can contain
local paths and command output.
