# Profile Manager

[All parts](../README.md) · Agent orchestration · **Pack**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## How can the same assistant write a page and review it safely?

**What it is**

Profile Manager gives an assistant distinct working roles. Each role has a purpose, a list of tools it may request, rules for when it needs confirmation and its own session notes. Preview the changes before switching. You can return to the previous role and pick up its notes.

**How it upgrades your harness**

Asking an assistant to review a draft can leave the editing tools it used a moment ago within reach. A connected host can use Profile Manager to stop edits during review. It can also keep the writer's thoughts out of the reviewer's notes. Switching back creates a fresh connection to the writer role, so an old edit request cannot run just because that role is active again.

<a href="../figures/profile-manager.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/profile-manager-mobile.webp">
    <img src="../figures/profile-manager.webp" alt="A writer can edit the page. The reviewer can comment only after approval. Switching back restores the writer's note and blocks old requests." width="100%">
  </picture>
</a>

### What actually changes?

| Action | Writer | Reviewer | Back to writer |
| --- | --- | --- | --- |
| Read the page | Available | Available | Available |
| Change the draft | Available | Blocked | Available for new requests |
| Comment | Available | Ask every time | Available |
| Recall the page note | Opening line | Caption check | Opening line |

The host still checks every tool request. Only the notes managed by this pack are separated automatically. A host must also separate chat history, external memory and files before promising a private workspace.

The nine installation profiles in StarLotus choose groups of packs to install. The roles here control how a connected assistant works during a session. You can add Profile Manager on its own.

### Try the switch

Open the extracted folder that contains `modules`. On Windows click the address bar, enter `powershell` and press Enter. On Linux or macOS open a terminal in that folder.

[PowerShell or bash]

    python -B modules/profile-manager/profiles.py --demo

Look at the three steps in the output. The reviewer gets `tool_denied` on an edit. The restored writer sees the original note. The previous request returns `stale_handle`. All actions use disposable examples.

## Install

A reviewer can check selected files with the [Project Extensions pack](../project-extensions/README.md#understand). The project must have its own selection even when two projects share a profile.

The optional [Learning Hooks pack](../learning-hooks/README.md#understand) can add a practice card after an eligible reply. Each profile can use its own deck and counter.

On the repository home page choose **Code**, then **Download ZIP**. Extract it and open a terminal in the folder containing `installer`. Change the example project path and preview the installation.

[PowerShell or bash]

    python -B installer/integrate.py --project "../my-project" --part profile-manager

Review the proposed changes, then repeat with `--apply --yes` to install. The pack adds guidance in `auto` mode. Keep the host disconnected until you have reviewed its tool bindings.

## Configure

Start with the two roles in [example.json](../../../modules/profile-manager/example.json). Edit a copy in a trusted location. Use the [host setup guide](../../../modules/profile-manager/README.md) to validate your copy, preview a switch and connect the host. A profile name never grants an account permission.

Use the same installation command with `--mode watch` to report matching requests or `--mode off` to disable guidance. Update the host mode too.

## Check the result

Confirm that a denied switch leaves the current role intact. Try a reviewer edit and a comment without confirmation. Both should stop. Return to the writer and check the original page note.

## Remove it

Finish or cancel pending work, close the host manager and restore the host's usual tool policy. Preview the integration command with `--remove` and apply it after review. Your separate host configuration remains yours.
