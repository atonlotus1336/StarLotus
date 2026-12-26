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

## Evaluate a repair

Use a full checkout for the [offline comparison](BLIND-REPAIRS.md#check-the-evidence).
Replaying recorded answers checks the scoring. To supply independent evidence,
choose a fresh issue in a repository you maintain. Record any role you had in
creating the kit or its evaluation.

1. Before running the assistant, write down the base revision, issue, time and
   token limits, allowed tools, retry policy and success criteria. Confirm a
   target test fails and control tests pass. Freeze the same checks for all runs.
2. Start from clean disposable copies. Hide the accepted patch, target location
   and tests. Use the same model and editing permissions. Rotate source alone,
   keyword search and behavior examples. Keep the note pool fixed.
3. Record the selected file, evidence IDs, time spent reviewing the output and
   any manual help. Include incomplete attempts. Inspect proposed edits before
   running them in isolation. Keep logs and private materials local.
4. Use the [receipt format](REPAIR-DECISIONS.md#compare-retrieval-modes) to
   compare tests. Record whether a passing change was lost after adding context.

For each condition report the project or anonymous ID, OS, model build, kit
revision, time limit, number attempted, passed, invalid, timed out and regressing,
plus review minutes. Include the first setup failure, even if you resolved it.
Share a redacted summary privately through an agreed channel. No automatic
upload is required.
