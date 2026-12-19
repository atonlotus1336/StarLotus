# Installer and Rollback

[All parts](../README.md) · Harness interoperability · **Full kit**

[Understand](#understand) · [Install](#install) · [Configure](#configure)

## Understand

Preview an installation, verify managed files and recover an earlier version.

Use the installer when you want the kit to track the files it manages. Keep program files in one directory and your own data in another. A preview reports planned work. Applying the plan writes the managed files. The doctor checks installation health and verification exercises the installed behavior.

## Try it on a small example

**Before** — Updating a copied folder replaces local edits and makes it hard to tell which version was tested.

**Try this** — Open the quick start and choose two new disposable directories. Run only the preview first. Compare its proposed target and data paths with your choices. Apply to the disposable target only after they match.

**Expected result** — The preview leaves the target unchanged. After installation, the doctor and verification commands should identify a healthy test client. A reference connection alone makes no live model call.

**Watch for this** — Before upgrading, review local differences and the rollback procedure. Rolling back managed files cannot restore separately stored personal data. Keep an independent backup of that data.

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
