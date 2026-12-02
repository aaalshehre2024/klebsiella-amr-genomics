# Supplementary Data S5 and S6 release addenda — 2 December 2026

This directory preserves the original S6 archive as ordered binary parts and documents adding S5 and S6 to the [existing v1.0.0 release](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0). S5 is reused byte-for-byte from its [existing dated repository directory](../../analysis_revisions/2026-12-01_M_K5_integration/).

Use the named S5 and S6 ZIP assets on the release page. The original tag and complete S1–S4 package keep their original scope; the tag's automatic source archives do not include these later additions.

## Files and scope

- `INPUT_MANIFEST.json`: repository paths, ordered S6 parts, byte counts and SHA-256 identities.
- `ORIGINAL_RELEASE_EXACT.json`: original release metadata, exact notes and original asset identities before the addendum.
- `ADDENDUM.md`: the dated note appended after the preserved original release notes.
- `Verification/S5_ARCHIVE_INTEGRITY.json` and `Verification/S6_ARCHIVE_INTEGRITY.json`: local archive, internal checksum and source-map checks made before publication.
- `S6_parts/`: byte-for-byte storage segments of the original 32,560,844-byte S6 ZIP; concatenate only in manifest order.

S6 includes the post hoc *iucD* record/reference audit, controlled nucleotide-only AMRFinderPlus results, targeted locus evidence for six selected exact assembly versions, Table S17 panels A–D, original source bytes, code and provenance. Its original availability statements describe its pre-deposition state.

## Reconstruct and verify locally

From a repository checkout with Python 3.10 or later:

```bash
python3 scripts/release_addenda/publish_addenda.py \
  --manifest release_addenda/2026-12-02_S5_S6/INPUT_MANIFEST.json \
  --output-dir local_outputs/supplementary-addenda \
  --verify-only
```

The local command verifies the frozen source bytes and ZIP structure and prepares the exact release payloads. It does not upload or modify GitHub and does not reproduce the scientific analyses.

The separate `supplementary-addenda.yml` workflow publishes only these named additions to the specified existing release, refuses mismatching pre-existing assets, checks the original tag and asset identities, and verifies anonymous downloads. It preserves the original release notes and appends `ADDENDUM.md`. The public verification receipt records the exact source commit used.

## Citation and rights

Cite the original S1–S4 release plus the specifically named, dated S5/S6 archives and their source commit or SHA-256 identities. The original release tag alone identifies the earlier source tree. No archival DOI is asserted.

Original S5 and S6 bytes, binary storage parts, source data and embedded third-party material retain their supplied source terms. The narrowly scoped MIT permission for new publication tools and documentation is listed in the root `LICENSE`.
