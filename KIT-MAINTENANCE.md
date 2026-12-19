# Maintaining the public distribution

This repository contains the tested client files. The maintainer snapshot and development history stay in the separate source repository. The client works without them. See [Getting started](GETTING-STARTED.md) and [the license](LICENSE).

## Reproduce the client

From a clean checkout, open a terminal in the folder containing this file. Use Python 3.11 or later. Choose a new output folder outside this repository.

[PowerShell or bash]

    python -B installer/kit.py build --output ../client-preview --apply --yes
    python -B installer/kit.py bundle --output ../client-preview.zip --apply --yes
    python -B modules/guards/test-dry-run-gate.py   # expect: 67 passed, 0 failed

## Before updating

Use a work branch. Configure a GitHub noreply address and a public name in repository-local Git settings. Set up your own ignored policy with the policy initializer and review its entries. Enable the included hook. Use Git Bash on Windows for the full scan.

[bash]

    python -B tools/init-maintainer-policy.py --root . --apply
    git config core.hooksPath .githooks
    python -B tools/check-doc-counts.py
    bash tools/scan-full-repo.sh

Keep local configuration, host permissions, runtime credentials and maintainer history private. Do not merge the private source repository into this distribution. Export only a freshly tested allowlist. Compare client bytes and both platform receipts against the approved build. Check the staged changes and all reachable Git objects for sensitive information before publication. Review release attachments separately.

Tests that compare the canonical repositories, restore the maintainer snapshot or require private tooling run in the source workspace. Use the installed doctor and verification commands for client checks.
