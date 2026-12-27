# installer — the client-safe staged installer

**Installer and Rollback** · [Understand](../docs/parts/installer/README.md#understand) · [Install](../docs/parts/installer/README.md#install) · [Configure](../docs/parts/installer/README.md#configure)

<a href="../docs/parts/figures/installer.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../docs/parts/figures/installer-mobile.webp">
    <img src="../docs/parts/figures/installer.webp" alt="What changes on your computer? Choose the smallest installation that covers your task. Preview first. Detach guidance and remove the managed core separately if needed." width="100%">
  </picture>
</a>

**Installing into a project?** Use [the universal installer](../docs/UNIVERSAL-INSTALL.md) for all compatible packs, a profile or individual parts. It previews project changes and includes rollback.

**What it is:** the deterministic client path. It installs a small core first and
keeps external services optional. Commands are dry-run by default and require both
`--apply` and `--yes` before writing.

**Why you'd want it:** if you're replicating the complete system (memory + RAG +
doctrine + modules) onto a new machine, staged-with-verification beats "run twenty
commands and hope." Every stage leaves evidence; a failed stage names itself.

## What's inside

- [Project installer](integrate.py) selects packs and manages project instructions.
- [Client lifecycle](kit.py) builds a client, installs it and checks managed files.
- [Registration guide](../docs/LOCAL-INTEGRATIONS.md) covers optional local host configuration.
- [Trial](lib/trial.py) uses disposable settings and verifies restoration.

The [snapshot](../docs/PRIVATE-SYSTEM-SNAPSHOT.md) and restoration scripts are maintainer-only.

## Use

Follow `../docs/QUICK-START.md`. The portable implementation is `kit.py`; the
PowerShell and shell files are thin entrypoints. Its lifecycle is:

`install` → `connect` → `doctor` → `verify` → `upgrade` / `rollback` → `uninstall`

Every mutating command is dry-run unless both `--apply` and `--yes` are present.
By default `connect` writes a descriptor. Native registration requires explicit options.
`verify` is provider-free. Upgrade snapshots the exact managed state and rolls it
back automatically on failure. Uninstall preserves the separate data root and
unmanaged recipient files.
