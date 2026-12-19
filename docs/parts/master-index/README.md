# Master Index

[All parts](../README.md) · Foundation · **Index template**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Find the right skill or reference by name and task. Keep a single canonical path per entry.

Choose this when the right instructions already exist but the agent opens several folders to find them. One row connects a recognizable task to an authoritative file. Keep inactive entries visible when they explain why a familiar option is unavailable.

## Try it on a small example

**Before** — A request to review an invoice causes a search through tax notes, templates and two obsolete checklists.

**Try this** — Add an active row for invoice review pointing to a sample checklist and an inactive row for the earlier edition. Ask which file to open for an invoice, then ask about a garden plan.

**Expected result** — The first request resolves to one active checklist. The second gets an explicit “no match”. An unrelated question should cost one index lookup.

**Watch for this** — Move the checklist in a test copy. The missing destination should be reported. A similar filename alone cannot establish that a replacement is authoritative.

## Install

For project guidance, preview this part from the [kit folder](../../UNIVERSAL-INSTALL.md). Replace the sample path with your project folder.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part master-index

Review the preview and add `--apply --yes` to apply it. This adds project instructions and stages the files. Follow the steps below for the actual example. You can also download just the files using the ZIP instructions below.

### How to use it

Copy the example table into your project, replace its paths and link it from the first file your agent reads. Maintain the rows by hand. The automatic generator is outside this distribution.

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py master-index`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../master-index.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Skill lookup exercise](../examples/master-index.md)

## Configure

Replace the sample entries with your own resource names, triggers and canonical paths. Test a known name, an ambiguous request and a missing entry.

To preview a change to this project's guidance, run the following from the kit folder. Replace the path and add `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part master-index --mode watch

## What connects

- **Data flow** — Intent → matching entry, availability and path.
- **Host requirements** — A client that reads a Markdown table and project files.
- **Optional companions** — [ICM Workspace](../icm/README.md), [Retrieval Playbook](../retrieval-playbook/README.md)

## Check the result

Find a known skill, label an inactive one and return no match for an unrelated request.

## Remove it

Remove the index pointer. Preserve the skill files.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
