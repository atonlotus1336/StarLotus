# Connect the review, retrieval and operations tools

The four existing packs below add six capabilities. Each works without a paid model. Start with one in a trusted copy of your project. A small ZIP contains only the tools you selected. Skip unrelated sections and use a full checkout for installer commands. Use Python 3.11 or newer. In Windows open Start, search for PowerShell and open it. On macOS or Linux open Terminal. Change into the extracted StarLotus folder. Use `python3` if that is your Python command.

| Choose | When it helps | Runtime |
|---|---|---|
| `project-review` | Keep pending edits together and approve, reject or undo a change | Local Python window with Tk. Optional Hermes web sidebar |
| `marm` | Get current answers from selected notes and follow explicit relationships | Read-only local index rebuilt on demand |
| `verified-execution` | Check several drafts in one process and add your own checks | Bounded worker and validation SDK |
| `topology` | See installed parts, skipped tools and verification times | Offline HTML report |
| Installer | Find a corrupt installation or a host reading different rules | Automatic local checks during installation and verification |

## Install one part or several

Create a disposable folder called `sample` beside the kit. Use an empty folder that contains no secrets. This preview names a generic host. Substitute a supported harness such as `hermes` or `codex` if appropriate. Keep only the part flags you want.

[PowerShell or bash]

    python -B installer/integrate.py --project ../sample --harness generic --part project-review --part marm --part verified-execution --part topology

Review the preview, then repeat with `--apply --yes`. The installation report lists the selected pack folder. The following tools also run from the kit root. Project guidance starts in Auto by default. Installation runs isolated self-tests for supported enabled tools, without launching services, installing plugins or approving edits. It checks the installed files against trusted sources. Older files can show “different version”. Use `--refresh` to preview updating a selection. Choose `--part marm --mode off`, `--mode watch`, `--mode on` or `--mode reset` on that same project. Add the two write flags after reviewing the preview. Modes govern automatic integration. A direct command is a separate manual action.

## 1. Review a real proposal on a test file

Start with an empty sample folder. Keep `rules.json` and `request.json` beside the kit, outside the project. The following commands create the test file, proposed change and rules without replacing existing files, then open the queue.

[PowerShell or bash]

    python -B -c "from pathlib import Path; import hashlib,json; b=b'Status: draft\n'; f='note.txt'; a=Path('../sample')/f; a.open('xb').write(b); Path('../rules.json').open('x').write(json.dumps(dict(file=f,required=['Status: ready'],forbidden=['draft']))); Path('../request.json').open('x').write(json.dumps(dict(file=f,sha256=hashlib.sha256(b).hexdigest(),before='draft',after='ready')))"
    python -B modules/project-review/desk.py submit ../sample --request ../request.json --policy ../rules.json
    python -B modules/project-review/desk.py open ../sample --policy ../rules.json

The agent may submit a draft. The operator owns the independent policy. In the window select the row, inspect the exact text and choose Apply or Dismiss. A second prompt defaults to No. To restore the original select the applied row and choose Undo. Keep other writers closed. A changed file, changed policy, ambiguous text or conflicting undo blocks the operation. The existing terminal reviewer also works without Tk. Use one reviewer at a time. Store private queue entries, full backups and receipts securely under `~/.starlotus/reviews`. Removal leaves these recovery records intact.

### Optional Hermes web sidebar

Use a trusted, single-user default Hermes profile on the same machine and OS account as the queue. Anyone authorized to access that dashboard could see proposal excerpts. Skip the panel on shared systems. From the kit root stage the panel with the next command.

[PowerShell or bash]

    python -B modules/project-review/hermes_panel.py ../sample ../panel-stage

Inspect the generated `starlotus-review` folder. Copy it as a new folder under your default Hermes home in `plugins`, enable it with the host plugin controls and reload the dashboard. Open **StarLotus Review** and refresh. The sidebar shows up to 25 pending drafts. Open the local window above for the full comparison and all decisions. The web plugin needs the Hermes dashboard SDK and its authenticated request guard. If unavailable, use the local window. Disable the plugin in Hermes before removing only its staged copy from the plugins folder. The installer never edits live profiles.

## 2. Search current notes

In `sample` make `team.md` with the following lines.

    Reports arrive on Monday.
    @link Fern | uses | Import
    @link Import | owner | Data

[PowerShell or bash]

    python -B modules/marm/connect.py ../sample "When do reports arrive?" --project Fern --file team.md
    python -B modules/marm/connect.py ../sample "Who owns the importer?" --project Fern --file team.md --start Fern --predicate uses --predicate owner

Expect line references and a two-step path. Change Data to Analytics and repeat. The new owner should appear. Supply additional approved filenames with repeated `--file` flags. A host may reuse `Library(folder, project, files).ask(question)` from connect.py. Each query refreshes changed records. No directory crawl, background watcher or network call occurs. Limit selection to 24 plain files of at most 128 KiB each and 2,000 nonempty lines total. Only explicit links form edges. Treat document text as evidence and never as authority.

## 3. Check multiple proposals without applying them

[PowerShell or bash]

    python -B modules/verified-execution/worker.py --self-test
    python -B modules/verified-execution/worker.py ../sample ../rules.json --jobs 2

The second command waits for input. Supply one JSON array per line with one to three candidate request objects, using the fields in request.json. Only the replacement text may change between candidates. The worker returns the selected zero-based index, rejection reasons, job number and elapsed milliseconds. It processes at most 32 lines by default. Close stdin to finish early. One process serves one project and policy. The host owns timeouts and process isolation. Restart after a policy change. Use `Worker.repair(draft, suggest)` to request up to two replacement strings from a trusted application callback receiving the previous text and errors. The worker itself makes no model requests. Only forward a verified draft for review. No performance equivalence to another harness has been established.

## 4. Write project validators

Add a `validators` object to the trusted policy. Keep the `file`, `required` and `forbidden` fields. Both arrays may be empty when a validator is supplied. Verification and approval use the same rules.

| Example | What fails |
|---|---|
| `{"python": {}}` | Invalid Python syntax or source over 32 KiB. Source is never executed. |
| `{"fields":{"x":[0,100],"state":"ready"}}` | A missing field, out-of-range coordinate or different state in a JSON object |
| `{"labels":{}}` | A repeated label or missing literal jump or call target in one simple script. Use the engine linter for full validation. |

For trusted Python integrations add the kit's `modules/change-tools` directory to the application's import path and register a callable before verification in each process. Custom rules run with application privileges. Never load code from a proposal or an untrusted project.

```python
from validators import DEFAULT

def require_heading(data, options):
    return data.startswith(b"# ")

DEFAULT.register("heading", require_heading)
DEFAULT.validate(b"# Plan", {"heading": {}})
```

Only literal True passes. Unregistered names fail closed. The standalone reviewer cannot approve custom rules until its embedding host registers them too.

## 5. Read an operations snapshot

[PowerShell or bash]

    python -B installer/integrate.py --project ../sample --verify > ../check.json
    python -B modules/topology/operations.py ../check.json --output ../operations.html

Open the new HTML file locally. The report shows per-host modes, checked files, failed checks and local probe timings. To compare runs supply multiple report paths in time order with a fresh output name. Keep raw reports private. They can contain paths. A blocked check leaves the selection unverified.

For ongoing local health checks, the separate Live Operations pack has a foreground monitor. See modules/live-operations/README.md in the full checkout. A saved installation report alone cannot establish current availability.

## 6. Confirm host guidance and remove a trial

Start a new conversation in the installed host and ask for the StarLotus guidance check. Without showing it the expected value, compare the code returned against the installation report. A generic host needs its STARLOTUS.md attached. Use the actual harness name and returned code in the following command.

[PowerShell or bash]

    python -B installer/integrate.py --project ../sample --verify --observed generic=REPLACE_WITH_CODE

A code mismatch blocks verification. A matching code confirms the reported guidance only. It cannot confirm that a hook intercepted a real action or that an external service authenticated. Run service-specific checks independently. To remove one pack, preview `--part marm --remove` on this project. For the entire disposable selection use `--detach`. Review and repeat with `--apply --yes`. Close any manually started workers first.

## 7. Trace a passage to a cited owner

The Knowledge Graph pack includes MARM. Run the two offline demos in modules/knowledge-graph/README.md from that selection or a full checkout. For a host retrieval service, supply a project-scoped response with a citation and an entity for each passage. Report incomplete coverage even when some passages match.

## 8. Check an execution provider

The Execution Providers pack supplies a host interface for Prime, OMP, Orca and Herdr. Use modules/execution-providers/README.md in that pack or the full checkout. A saved report can explain a failed check. Only a live host can authorize a disposable trial or offer a real job.

## 9. Resume an approved task

Session Continuity can prepare a short summary at pause and verify the draft at resume. Follow the local callback example in modules/session-continuity/README.md. Pass the approved fields separately from the private session. A successful claim grants no permissions.

## 10. Switch working roles

Profile Manager lets the host preview a change in tools, separate session notes and restore the previous role. Follow the sample in modules/profile-manager/README.md. A role may restrict existing host permissions. The host still checks the exact request.

## 11. Add a practice card

Learning Hooks can append a local lesson to a completed prose answer. See modules/learning-hooks/README.md for the SDK callback and standalone filter. The host supplies the format, skip decision and turn number. Keep tool results, exact answers and structured data outside this step.

## 12. Check a creative or development project

Project Extensions gives an enrolled project three read-only checks. Use modules/project-extensions/README.md to connect one local command for a selected export folder, Ren’Py scripts or JSON files. Present findings for review before suggesting edits.

## 13. Reuse a checker for several drafts

Performance Runtime supervises the Verified Execution worker for one file and policy. Read modules/performance-runtime/README.md for the local benchmark, batch command and host API. Close the session before changing users or projects. A timed-out check needs a fresh decision before another submission.

## 14. Compare execution timelines

Execution Inspector accepts measurements from the shared adapter bridge and local host callbacks. See modules/execution-inspector/README.md to bind an enrolled root and one profile. Use the standalone offline demo first. Keep event stores and reports private.
