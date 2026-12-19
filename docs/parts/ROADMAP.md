# Proposed release order

These are preparation milestones. The underlying managed installer still identifies its v2.2.0 baseline. Do not tag the preview or replace a published archive.

| Candidate | Include | Acceptance before release |
|---|---|---|
| 2.2.1 | Reconcile portable fixes from the local candidate with GitHub’s current documentation and checksums | Check routing and retry regressions, preserve installed data and isolate maintainer-only files. |
| 2.3.0 | Publish the catalog, compatibility guide and attribution | Check every card against the distributed ZIP. Verify the personal-use terms and notices in each archive. |
| 2.4.0 | Promote selective file packs into supported installation profiles | Check add, remove, shared dependencies, upgrade and rollback on clean recipient machines. |
| 2.5.0 | Port additional verified capabilities | Require an example, origin, negative test and independent host evidence for each. |
| 3.0.0 | Qualify modular distribution and the MARM runtime | Test degraded retrieval, citations, graph rebuild and cross-harness interoperability. |

## How the preview is organized

The new layer order lives in [the catalog](README.md). The existing source paths stay stable. There is one card per capability, one registry and one selection tool. No new generated folders are required in a recipient project.

The registry separates full operational requirements (`requires`) from file-pack dependencies (`pack_requires`). The latter can be empty for manual examples. A package with no `pack_files` is unavailable for individual export. Each selection includes the distribution notices and verified file hashes. Baseline paths describe the published v2.2.0 ZIP. Test new payloads independently.

For each proposed update, record the upstream revision, changed IDs, per-part version, host requirements, included files, test evidence, license and rollback instructions. Keep credentials, machine paths, personal data and runtime authorization outside recipient packages.
