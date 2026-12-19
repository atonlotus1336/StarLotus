# Client quick start — ten-minute provider-free path

**Installing into a project?** Use [the universal installer](UNIVERSAL-INSTALL.md) for all compatible packs, a profile or individual parts. It previews project changes and includes rollback.

Prerequisite: Python 3.11 or newer. The core does not require an LLM, GPU, cloud
account, or API key.

Allow about ten minutes, depending on the machine. At the end, installation and
deterministic checks pass. One adapter has a reference-only descriptor.
No runtime activation or provider calls occur.

A small local model should receive only `SMALL-MODEL-INSTALL.md` while guiding
these commands.

## Windows PowerShell

```powershell
python installer/kit.py install --target C:\Users\alice\StarLotus --data-dir C:\Users\alice\StarLotus-data --harness generic
python installer/kit.py install --target C:\Users\alice\StarLotus --data-dir C:\Users\alice\StarLotus-data --harness generic --apply --yes
python installer/kit.py connect --target C:\Users\alice\StarLotus --harness hermes
python installer/kit.py connect --target C:\Users\alice\StarLotus --harness hermes --apply --yes
python installer/kit.py doctor --target C:\Users\alice\StarLotus
python installer/kit.py verify --target C:\Users\alice\StarLotus --harness hermes
```

The first command is a dry run and writes nothing. Review its result before the
second command. A successful doctor result is `PASS`.

## Linux, WSL, or macOS

```sh
python3 installer/kit.py install --target "$HOME/StarLotus" --data-dir "$HOME/StarLotus-data" --harness generic
python3 installer/kit.py install --target "$HOME/StarLotus" --data-dir "$HOME/StarLotus-data" --harness generic --apply --yes
python3 installer/kit.py connect --target "$HOME/StarLotus" --harness hermes
python3 installer/kit.py connect --target "$HOME/StarLotus" --harness hermes --apply --yes
python3 installer/kit.py doctor --target "$HOME/StarLotus"
python3 installer/kit.py verify --target "$HOME/StarLotus" --harness hermes
```

The supported harness names are `hermes`, `opencode`, `pi`, `antigravity`,
`codex`, `claude-code`, `moa`, and `cursor`. `connect` writes only a local descriptor and
keeps it `installed-not-activated`. It does not edit the harness, call a provider,
or start a service. Defaults are recipient-local references. If you supply
references, use only `env://`, `file://`, `secret://`, or `recipient://` values.

Run `verify` without `--harness` for the entire provider-free SDK verification
matrix. Run it with one harness name for that adapter's conformance path.

If the final command does not report `PASS`, leave the harness inactive and use
[`TROUBLESHOOTING.md`](TROUBLESHOOTING.md). Do not work around a failed gate by
copying credentials into the kit or enabling a provider fallback.

## Run a task in Codex on Windows

Use your own Codex CLI sign-in. From the kit source folder, run the Windows
install steps above and use `--harness codex` for the connect and verify steps.
Check your sign-in with `codex login status`.

Choose a small Python project that already has `unittest` tests. Add the
following instructions to `AGENTS.md` at the project root. Replace the example
kit path with your installation path. If you use a different test command,
replace it in both places.

````markdown
Before running the test command `python -B -m unittest -v`, consult the StarLotus guard by running this PowerShell check.

```powershell
'{"tool_name":"PowerShell","tool_input":{"command":"python -B -m unittest -v"}}' | python -B 'C:/path/to/installed-starlotus/modules/guards/dry-run-gate.py'
```

The JSON is a command description. If the guard is silent and exits successfully, run the test command. If the guard returns a decision, report it and wait for the user.
````

From the project root, open a new Codex session, for example with
`codex --sandbox workspace-write`. Ask Codex to fix a small bug and follow
the project instructions when it runs tests. Check that it consulted the
StarLotus guard before running the tests, then review the diff and test results.

This setup uses an advisory check. Codex has to follow the project instructions
to run it. To disconnect, remove these instructions and start a new session.

## Upgrade and rollback

Run the new release's `kit.py` against the existing install:

```sh
python3 installer/kit.py upgrade --target "$HOME/StarLotus"
python3 installer/kit.py upgrade --target "$HOME/StarLotus" --apply --yes
python3 installer/kit.py verify --target "$HOME/StarLotus"
```

The confirmed upgrade first snapshots every managed file beneath the separate
data directory. It preserves local configuration and connection descriptors. A
failed upgrade automatically restores the snapshot. To deliberately restore the
last snapshot:

```sh
python3 installer/kit.py rollback --target "$HOME/StarLotus"
python3 installer/kit.py rollback --target "$HOME/StarLotus" --apply --yes
```

To remove the installed program while preserving memory:

```sh
python3 installer/kit.py uninstall --target "$HOME/StarLotus"
python3 installer/kit.py uninstall --target "$HOME/StarLotus" --apply --yes
```

Uninstall removes only files named in `managed-files.json`, then removes that
controller manifest. The separate data directory and unmanaged recipient files
remain untouched.
