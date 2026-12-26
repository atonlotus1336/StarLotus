# Prime and OMP on a recipient host

## Public checkout

The [portable worker contract](../modules/prime-omp/README.md) describes the
interface. A recipient supplies the worker runtime and an authorized host.
The private Hermes installation and restore utility are excluded from this
distribution. No private checkout is needed for the [offline trial](INDEPENDENT-TRIAL.md).

From the repository root, check the diagnostic against its own examples.

[PowerShell or bash]

    python -B modules/prime-omp/diagnose-prime-omp.py --selftest

A passing self-test covers simulated inputs only. For an existing host, check
tool discovery, then request a disposable change in an isolated test project.
Inspect the proposal and verify the changed files with a separate test. Confirm
that withdrawing the worker binding prevents a second submission. Keep review
and merge approval separate. Stop if delivery is uncertain.

See [worker transport](../modules/worker-transport/README.md) for the local
protocol and [observed host behavior](BENCHMARKS.md#what-works-inside-a-host)
for the scope of the published client trials.
