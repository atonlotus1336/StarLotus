# Installer and Rollback

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

<a name="understand"></a>

## Add or remove parts without losing track of local changes

**What it is**

Installer and Rollback is the kit's deployment tool. It previews a selection, tracks the files it manages and records what it needs to restore a previous installation.

**How it upgrades your harness**

You can try a small upgrade, verify what landed and recover a prior setup without reconstructing every change by hand. Its recovery scope is the managed installation. Use separate backups for project data.

<a href="../figures/installer.webp">
  <picture>
    <source media="(max-width: 740px)" srcset="../figures/installer-mobile.webp">
    <img src="../figures/installer.webp" alt="What changes on your computer? Choose the smallest installation that covers your task. Preview first. Detach guidance and remove the managed core separately if needed." width="100%">
  </picture>
</a>

## I only want better reviews. What will change on my computer?

Imagine you want help judging claims in a draft. You can read the Constitution in a chat, add its project instructions or install the entire shared system. Those choices leave very different footprints.

| Choice | What changes | How to undo it |
|---|---|---|
| Read the guide | Nothing on disk | End the chat. |
| Select only Constitution | A managed section in the project's instruction file and a private copy of the pack | Detach the guidance. |
| Install everything | Project guidance, all selectable packs and the managed core | Detach the guidance and use the core's removal command if needed. |

To try just the Constitution, use `--part constitution` in the [project installer](../../UNIVERSAL-INSTALL.md). Choose `--all` only when you want all the packs and the managed core.

A **preview** lets you inspect the proposed changes before writing them. **Doctor** checks the installation's health. **Verify** exercises installed behavior. A fresh client session tells you whether the app actually read its new project instructions.

Project rollback restores the previous selection. It keeps the private backups and staged files so you can recover them later.

## Install

This capability ships with the [full kit](../../UNIVERSAL-INSTALL.md). Choose `--all` for a project installation or follow the [core quick start](../../QUICK-START.md). Separate runtime connections may still be required.

### How to use it

Follow the full quick start using Python 3.11 or newer. Start with the generic client. Use the update and removal guide before moving to your working project.

Use the [full-kit quick start](../../QUICK-START.md). The file selector has no separate package for this feature.

[Updates and removal](../../UPDATE-AND-REMOVE.md) · [Technical guide](../../../docs/QUICK-START.md)

## Configure

Choose separate program and data directories and the intended project. Preview the file list. Verify the resulting installation before connecting a client.

## What connects

- **Data flow** — Kit and target → preview, managed files and recovery record.
- **Host requirements** — Python 3.11+ and separate local data and install directories.

## Check the result

Preview in a disposable location and verify no managed files were written.

## Remove it

Use the documented rollback route. Preserve user data.

## Origin

StarLotus kit component. [Attribution](../../../ATTRIBUTION.md) · [Architecture](../../ARCHITECTURE.md)
