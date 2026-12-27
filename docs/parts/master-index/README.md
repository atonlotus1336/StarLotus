# Master Index

[All parts](../README.md) · Foundation · **Index template**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## One directory for skills and reference material

**What it is**

The Master Index is a directory you maintain for the tools, skills and documents an assistant can use. Each entry names the task it helps with and points to the authoritative copy.

**How it upgrades your harness**

An agent can start in the right place without reading a whole workspace or choosing among outdated duplicates. Populate the template with your own locations. It cannot discover a moved file until you update its entry.

<a href="../figures/master-index.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/master-index-mobile.webp">
    <img src="../figures/master-index.webp" alt="Where should the agent look first? The index points each task to a current source. A matching filename alone cannot tell you which copy is current." width="100%">
  </picture>
</a>

## Where does the assistant look first?

Imagine a folder with three old checklists, a current review policy and a deployment manual. Searching everything for “release” brings back all five. A **Master Index** gives the assistant a short list of destinations to consult first.

| Someone asks for… | Open… | Availability |
|---|---|---|
| “Check the release notes” | Release review checklist | Available |
| “Are we using the same terms throughout?” | Glossary check | Available |
| “Deploy this build” | Deployment instructions | Inactive |

A request to review the notes now leads to one checklist. A request to deploy stops at the inactive entry. A request for gardening advice has no match. Each outcome is useful.

The pack is an editable Markdown table. Put the detailed instructions in the destination file. When the checklist changes, you only need to update one copy.

## Install

Copy the example table into your project, replace its paths and link it from the first file your agent reads. Maintain the rows by hand. The automatic generator is outside this distribution.

### Add to your project

Preview from the [kit folder](../../UNIVERSAL-INSTALL.md) with your project path. Append `--apply --yes` after reviewing the changes.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part master-index

### Get the files separately

From the [extracted kit folder](../../../GETTING-STARTED.md), preview the selection in PowerShell with `python -B installer/parts.py master-index`. On Linux or macOS, use `python3`. To create the ZIP, append `--output ../master-index.zip --apply --yes`. Extract it and open `starlotus-parts/START.md`.

[Skill lookup exercise](../examples/master-index.md)

## Configure

Replace the sample entries with your own resource names, triggers and canonical paths. Test a known name, an ambiguous request and a missing entry.

Optional project setting — `watch` asks the assistant to report a match without applying the rule. Preview below, then append `--apply --yes` to save. [Compare modes and runtime settings](../../PACK-CONTROLS.md).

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
