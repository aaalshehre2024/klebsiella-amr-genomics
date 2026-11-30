# Archival DOI for the final evidence deposit

## Current status

This repository version does not assert that an archival DOI has been registered. The intended evidence release is [`kp-final-deposit-2026-11-30-v1.0.0`](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0). Confirm that the release is published and that its assets pass download verification before treating it as a completed public deposit.

The recommended archival object is the exact verified research package, including S1–S4, its source index and verification evidence, together with the source-code snapshot for the release commit. A DOI for a source repository snapshot should not be described as preserving separately attached evidence unless that evidence is actually present in the archival record.

## Recommended Zenodo route

1. Download the published GitHub release assets. Retain the complete ZIP and standalone S1–S4 checksums, the release tag, its exact commit SHA and the verification reports. Keep the original filenames.
2. Create a Zenodo upload. Upload the complete verified package, the source-code snapshot tied to the release commit, and the reviewer/verification materials needed outside the package. Standalone S1–S4 may also be uploaded for convenient individual access; they duplicate the corresponding preserved members of the complete package.
3. Enter the deposit title, version, verified creators and the actual publication date. Link the exact GitHub release and commit. Use the deposited evidence's own metadata; do not infer an ORCID, a contributor list or a journal publication status.
4. Review licenses explicitly. Zenodo defaults to CC-BY-4.0, which must not be accepted as a blanket license for this mixed package. The new files listed in the root LICENSE are MIT-licensed. Preserved research inputs, historical code and third-party materials retain their source terms. Zenodo supports multiple licenses and custom rights statements; describe these scopes and link the deposited rights notice.
5. If a DOI needs to appear inside the final archival files before upload, reserve it through the draft's DOI field. Record the actual reservation; do not invent a placeholder identifier. Reservation alone does not publish a DOI record.
6. Inspect the file inventory, metadata and rights statement, then publish when ready. Confirm that the resulting DOI resolves to the intended record and that the record exposes the exact evidence files and recorded checksums.
7. Use the **version-specific DOI** in the manuscript's Data Availability Statement and repository citation. Record the concept DOI separately if desired for discovery of the evolving deposit series. Add the real DOI to repository metadata without changing the already frozen evidence files or moving the release tag.

The journal article DOI is a separate identifier. Do not place it in the evidence upload's own DOI field. When an article DOI becomes available, link it as a related research output.

## GitHub integration alternative

Zenodo can archive new releases from an enabled public GitHub repository. Enable the specific repository in the connected Zenodo account before relying on that integration. Inspect the resulting record and file inventory after processing.

Do not assume the integration includes every separately uploaded GitHub release asset. Zenodo's official issue tracker has an open request for release-asset inclusion, including reports that source ZIPs are archived while attachments are omitted. A manual upload of the verified evidence package avoids depending on attachment ingestion. If the evidence is retained in the repository as binary parts, confirm that those parts and their reconstruction tools are present in the archived source snapshot as well.

## Citation and license metadata

GitHub reads `CITATION.cff` to offer a repository citation. This version identifies the evidence deposit and known author but does not assert a single license for the mixed package or an unregistered DOI.

If both `.zenodo.json` and `CITATION.cff` are present, Zenodo uses `.zenodo.json` for import metadata and ignores the CFF metadata. For license selection, Zenodo checks `.zenodo.json`, CFF, repository license information and then its default. Consequently, omitting a blanket license from CFF is not sufficient to validate the imported record's rights statement. This repository does not add `.zenodo.json`; review archival metadata explicitly.

## Official guidance

- [GitHub: Referencing and citing content](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content).
- [GitHub: About CITATION files](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-citation-files).
- [Zenodo: Enable a repository](https://help.zenodo.org/docs/github/enable-repository/).
- [Zenodo: Create a new upload](https://help.zenodo.org/docs/deposit/create-new-upload/).
- [Zenodo: Reserve a DOI](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/).
- [Zenodo: Licenses and rights, including mixed licenses](https://help.zenodo.org/docs/deposit/describe-records/licenses/).
- [Zenodo: DOI versioning](https://zenodo.org/help/versioning).
- [Zenodo: CITATION.cff metadata](https://help.zenodo.org/docs/github/describe-software/citation-file/).
- [Zenodo: .zenodo.json precedence](https://help.zenodo.org/docs/github/describe-software/zenodo-json/).
- [Zenodo: License precedence for GitHub imports](https://support.zenodo.org/help/en-gb/24-github-integration/149-how-to-specify-a-license-for-a-software-record-on-github).
- [Zenodo issue #1235: Inclusion of release assets](https://github.com/zenodo/zenodo/issues/1235).

Guidance checked on 30 November 2026. Account connection, DOI reservation and Zenodo publication are separate from creating the GitHub deposit; none is claimed merely because this guide is present.
