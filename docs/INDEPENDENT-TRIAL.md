# Try StarLotus on a clean machine

Can someone new find a project decision and undo setup without help? Try
this once before contacting the maintainer. No account, model, editor, Git
checkout or package installation is required. Use Python 3.11 or later
with SQLite FTS5. Read the scripts before running them. You can disconnect
from the network.

1. Check the ZIP against the SHA-256 supplied separately. On Windows use
   `Get-FileHash .\StarLotus-Independent-Test.zip` in PowerShell. On Linux
   use `sha256sum StarLotus-Independent-Test.zip` in bash.
2. Extract the ZIP into a new folder. Open the **StarLotus** directory
   containing `modules` and `installer`. Start timing here.
3. Run the command for your shell.

[PowerShell]

    py -3 -I -S -B installer/lib/trial.py

[bash]

    python3 -I -S -B installer/lib/trial.py

If your Python executable is called `python`, substitute that for `py -3`
or `python3`. Expect five completed steps and **PASS**. A failure exits
with a nonzero status. Record the first failure even if a retry works.

The trial builds an index from the included Fern example, registers three
read-only tools in temporary settings, checks an actual MCP citation and
two links, tries an absent term and checks byte-for-byte restoration.
The temporary directory is removed on normal exit. No real assistant
profile is used. Nothing is sent back automatically.

## Optional hands-on check

Use the [local guide](LOCAL-INTEGRATIONS.md) through “Build and inspect
a snapshot” in a fresh directory. Find why Fern chose CSV and which team
owns the component it uses. Report the decision ID and the two link IDs.
Keep your own settings and private data out of this exercise.

## What to return privately to the person who sent the kit

- Paste the printed JSON after reviewing it. If the script did not start,
  send the failure description without account names or paths.
- Include the ZIP digest, elapsed minutes, whether you needed assistance,
  and whether you have used this project before.
- Include your answers if you tried the optional exercise. Describe the
  first confusing step and what you expected to happen.

Keep failed attempts in the report. A successful local trial only covers
these checks. It does not certify a live assistant or a coding speedup.
See the [license](../LICENSE) and [third-party notices](../THIRD-PARTY-NOTICES.md).
