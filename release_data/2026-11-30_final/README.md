# Final evidence deposit — 30 November 2026

This directory preserves the unchanged **29 November 2026 supplementary package** and exposes selected source files for convenient review. Start with the [reviewer guide](../../docs/FINAL_DEPOSIT.md) or the [versioned release](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0), which records publication status and downloadable assets.

## Files to inspect

| Location | Purpose |
|---|---|
| [INPUT_MANIFEST.json](INPUT_MANIFEST.json) | Original complete-package identity, recorded storage parts and exposed-file identities |
| [publication_source_index.json](publication_source_index.json) | Unchanged source map for Tables S1–S16, Figures S1–S2 and corrected main Figure 1 |
| [Figure1/](Figure1/) | Unchanged S4 figure-source CSVs, membership records, derivation/rendering scripts and provenance |
| [Source_composition/](Source_composition/) | Unchanged S4 source-composition outputs and the explicit 29-record missingness correction |
| [Tables/](Tables/) | Corrected T01b missingness table and its change record |
| [Publication_Tables/](Publication_Tables/) | Preserved CSV panels used for the supplementary tables |

The source index's paths remain relative to the **extracted complete package root**. Its canonical package path is `Tables/publication_source_index.json`; this browsing copy has not been rewritten. The Figure1 and Source_composition folders preserve their original S4 contents and scope notes.

## Reconstruct and verify

Run these commands from the **repository root**:

```bash
python3 scripts/final_deposit/verify_deposit.py --output-dir local_outputs/final-deposit
python3 scripts/final_deposit/reproduce_current.py --deposit local_outputs/final-deposit --output-dir local_outputs/final-reproduction
```

The complete original file is `Kp_Submission_Supplementary_Package_2026-11-29.zip`, **36,379,940 bytes**, with SHA-256:

```text
bd6c652a0b0f55e441e8c8aba1ce6751b172ff0212451cea0213afbf6bcc7e87
```

Its recorded binary parts reconstruct these exact bytes. S1–S4 remain inside the complete package under their original filenames in `Source_archives/`; standalone copies are intended as release assets. File-identity checks and numerical reconstruction have distinct scopes, documented in the reviewer guide.

## Scope and permissions

The preserved Word/PDF documents and embedded READMEs are dated snapshots. They do not identify the author's latest corrected submission manuscript. No new sequence annotation, phenotype testing or phylogenetic inference is performed by publishing these materials.

This newly authored directory README is covered by the scoped [MIT license](../../LICENSE). The preserved package, binary parts and unchanged exposed source files retain their existing terms; they are not relicensed by this README. See [licensing status](../../docs/LICENSING_STATUS.md).
