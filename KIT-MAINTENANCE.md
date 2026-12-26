# Maintaining the public distribution

This repository contains the tested client files. The maintainer snapshot and development history stay in the separate source repository. The client works without them. See [Getting started](GETTING-STARTED.md) and [the license](LICENSE).

## Reproduce the client

From a clean checkout, open a terminal in the folder containing this file. Use Python 3.11 or later. Choose a new output folder outside this repository.

[PowerShell or bash]

    python -B installer/kit.py build --output ../client-preview --apply --yes
    python -B installer/kit.py bundle --output ../client-preview.zip --apply --yes
    python -B modules/guards/test-dry-run-gate.py   # expect: 67 passed, 0 failed

## Public release checks

[PowerShell or bash]

    python -B tools/check-release.py --selftest
    python -B tools/check-release.py
    python -B modules/benchmarks/levels.py --verify docs/LEVEL-TRIALS.md

Compare the printed About text with GitHub. Pass the current description to
`--about` for an exact check. Update it separately with owner approval.
Keep the changelog under Unreleased until a tagged release exists. Recheck
the README, active catalogue, version references, archive contents, checksums
and all local links on the exact proposed commit. Historical baselines retain
their original identifiers.

## Before updating

Use a work branch. Configure a GitHub noreply address and a public name in repository-local Git settings. Set up your own ignored policy with the policy initializer and review its entries. Enable the included hook. Use Git Bash on Windows for the full scan.

[bash]

    python -B tools/init-maintainer-policy.py --root . --apply
    git config core.hooksPath .githooks
    python -B tools/check-doc-counts.py
    bash tools/scan-full-repo.sh

Keep local configuration, host permissions, runtime credentials and maintainer history private. Do not merge the private source repository into this distribution. Export only a freshly tested allowlist. Compare client bytes and both platform receipts against the approved build. Check the staged changes and all reachable Git objects for sensitive information before publication. Review release attachments separately.

Tests that compare the canonical repositories, restore the maintainer snapshot or require private tooling run in the source workspace. Use the installed doctor and verification commands for client checks.

## Test prerequisites

Run `python -B -m pytest -q -rs installer/tests` from the repository with pytest installed. Missing private snapshot tools, the external retrieval server, the broker snapshot and separate canonical sources produce explicit skips in a client checkout. The scanner tests need Git, POSIX Bash and the repository tools. The portable execution verification runs without the source workspace.

For a maintainer qualification, set `STARLOTUS_REQUIRE_MAINTAINER_TESTS=1` in the test process. Missing maintainer inputs then fail the checks. Setting `STARLOTUS_SOURCE_WORKSPACE` also requires the requested source comparisons. A skip cannot qualify an external integration. Never bundle private sources to satisfy public tests.
