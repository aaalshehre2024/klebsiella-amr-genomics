# Final evidence deposit: reviewer guide

## Identity and status

| Field | Value |
|---|---|
| Repository | [`aaalshehre2024/klebsiella-amr-genomics`](https://github.com/aaalshehre2024/klebsiella-amr-genomics) |
| Deposit version | `1.0.0` |
| Release tag | `kp-final-deposit-2026-11-30-v1.0.0` |
| Release title | K. pneumoniae final evidence deposit v1.0.0 (S1–S4) |
| Frozen package date | 29 November 2026 |
| Complete ZIP | `Kp_Submission_Supplementary_Package_2026-11-29.zip` |
| Complete ZIP size | 36,379,940 bytes |
| SHA-256 | `bd6c652a0b0f55e441e8c8aba1ce6751b172ff0212451cea0213afbf6bcc7e87` |

The [versioned release page](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0) is the source for publication status, asset availability and release verification results. A tag or a prepared workflow alone is not proof that the assets have been published. Inspect the actual workflow outcome and release assets.

The complete package is preserved unchanged. Files dated 29 November or earlier remain snapshots of their respective builds. In particular, the archived Word/PDF documents do not establish the identity of the latest author-corrected submission manuscript.

## Download and storage layout

The intended release assets include the complete ZIP, standalone S1–S4 archives, `SHA256SUMS.txt` and the verification reports/logs produced for the release. Reviewers can choose the complete ZIP for all materials or a standalone archive for a specific audit. The release record should identify successful verification of the publicly downloadable assets.

In the Git repository, [`release_data/2026-11-30_final/`](../release_data/2026-11-30_final/) holds the input manifest and binary storage parts of the complete ZIP. These parts preserve its bytes and are reconstructed by the verification command. GitHub's automatically generated source-code ZIP is a snapshot of the repository, so its contents and hash differ from the separately named complete supplementary package.

### S1–S4 archive identities

| Label | Original archive filename | Bytes | SHA-256 |
|---|---|---:|---|
| S1 | `Kp_Updated_Results_Evidence_2026-11-08.zip` | 16,970,397 | `52020b53cf3de9074a4409267a18d13212bb994aafd0045378a5bd9595f42214` |
| S2 | `Kp_Reviewer_Support_2026-11-14.zip` | 98,982 | `903f4881ad56ba113c5f682f7f569c9a2e166fdc008301c486681703112dee12` |
| S3 | `Kp_Revision_QC_iucD_Audit_2026-11-15.zip` | 184,382 | `d2890de57cea713b64c50bf40a357640b14abd06984e4dcc6ce8c103a3a4dd40` |
| S4 | `Kp_Final_Verification_and_Source_Composition_2026-11-29.zip` | 893,115 | `fb47624d9780659d41a7491087f4b1527104a857cdb3c6c7df00c4464d1c81a0` |

These identities are recorded in the preserved publication source index. Within the complete ZIP, the four archives are under `Source_archives/`.

## Find the evidence for a table or figure

The canonical index is `Tables/publication_source_index.json` inside the extracted complete package. It maps Tables S1–S16, Supplementary Figures S1–S2 and the replacement main Figure 1 to source records, archive members, preparation scripts and verification scope. The [repository browsing copy](../release_data/2026-11-30_final/publication_source_index.json) is unchanged. Its paths remain relative to the complete package root, not the browsing directory.

| Package-relative location | Contents and use |
|---|---|
| `publication_tables.json` and `Publication_Tables/` | Displayed supplementary table cells, including the current S14–S16 panels |
| `Tables/T01b_source_field_missingness.csv` and its `.correction.json` | Current missingness table and the eight recorded cell changes |
| `Tables/T16*.csv` | Source composition, literal exported values, correction cells and the 29 affected records |
| `Main_Figure_1/` | Corrected main Figure 1 in PDF, SVG and PNG, with caption |
| `Source_archives/` | Original S1–S4 ZIPs with their preserved internal organization |
| `Scripts/` | Archived preparation scripts and explicit version-scope notes |
| `Verification/` | Dated package/document verification records |
| `Historical/` | Previous tables, index, manifests and exact prior document used as a build input |

After extracting S4, its `Figure1/` directory contains source-derivation and rendering scripts, four panel CSVs, record memberships and input hashes. Its `Source_composition/` directory contains the correction evidence. Both are also exposed unchanged for browsing in the repository's final-deposit directory.

## Run the current checks

Run from a checkout of the versioned repository. Python 3.10 or later is required. Use fresh output directories so evidence from different runs is distinguishable.

### 1. File identity and extraction

```bash
python3 scripts/final_deposit/verify_deposit.py --output-dir local_outputs/final-deposit
```

This reconstructs the complete ZIP from its recorded binary parts, compares the expected archive identity and checks/extracts the preserved package. It also checks the identities of the standalone source archives and the exposed browsing copies. A successful result means the supplied bytes agree with the manifest and preserved checksums. It does not by itself validate numerical conclusions.

### 2. Current correction and Figure 1 numerical sources

```bash
python3 scripts/final_deposit/reproduce_current.py --deposit local_outputs/final-deposit --output-dir local_outputs/final-reproduction
```

This wrapper uses the archived source-composition and Figure 1 scripts with the frozen evidence, and compares the reconstructed outputs with the preserved current outputs. The location correction and Figure 1 source tables have a specific, inspectable scope; this command does not mean that every historical script or every sentence of a later manuscript was rerun.

### 3. Optional Figure 1 rendering

```bash
python3 scripts/final_deposit/reproduce_current.py --deposit local_outputs/final-deposit --output-dir local_outputs/final-reproduction-with-figure --render
```

The rendering option requires `matplotlib`. Source derivation and integrity checking use the Python standard library. The archived Figure 1 README documents the original source and rendering commands. PDF/SVG metadata and some visual details may vary across plotting environments; compare numerical source values separately from binary figure identity.

For lower-level source-composition commands, consult the preserved package `README.txt` and `Scripts/README_VERSION_SCOPE.txt`. The original `build_verified_tables.py` retains the earlier T01b missingness rule. Apply the explicit S4 correction when reconstructing the current T01b; do not silently substitute an earlier output.

## Verification scopes

| Evidence | What it supports | What it does not establish |
|---|---|---|
| ZIP CRC, byte sizes, SHA-256 and manifests | Integrity, exact file identity and coverage of the recorded payload | Scientific validity of calculations or biological interpretation |
| Current reconstruction wrapper | Source-composition correction and Figure 1 source derivation from the frozen inputs | A new genome-annotation or phenotype-validation run |
| Archived S4 pipeline reports | Their stated comparisons of archived numerical outputs and figure-source tables | Verification of unstated later manuscript changes |
| Archived text-audit assertions | The explicitly named, dated text and endpoints | Certification of the latest author-corrected manuscript |
| Document and figure visual checks | The specified document or figure export and inspection scope | Scientific validation of every claim in a paper |

S4 records six original pipeline stages, comparisons of 38 numerical CSVs, four parsed JSON summaries and four figure-source CSVs. Its 218 text assertions apply to the archived 8 November Results text; newer targeted assertions and S2/S3 rerun comparisons have separate stated scopes. These are preserved reports, not new runs implied by publishing the deposit. Inspect their dates, commands and exact inputs before citing their results.

## Source-composition correction

The updated missingness rule reclassifies 29 Location values reading `missing: data agreement established pre-2023` as explicit missingness. The corrected totals are 990 blanks, 137 explicit missingness values and 19,214 reported values. Eight cells across four rows change. The original table is retained in `Historical/Original_T01b_source_field_missingness_2026-11-22.csv`; `T16f` identifies the changed cells and `T16g` identifies the affected records.

This classification correction leaves raw S1–S3 ZIPs and the archived AMR, virulence and typing endpoints unchanged. Reported date bounds and geography describe the selected frozen exports; they do not establish retrieval dates, continuous sampling, representativeness or population prevalence.

## Scientific limits and historical provenance

The deposit reconstructs frozen metadata, exact-accession linkage and archived marker summaries. It does not rerun genome assembly, Kleborate/AMRFinderPlus, laboratory testing or phylogenetic inference. Original export-selection queries, retrieval dates and endpoint-decision timing remain unestablished where the archived provenance does not supply them. Sequence annotations alone do not establish intact functional genes, plasmid co-location, transmission or clinical validation.

Historical commit [`d618942a6e0e218621cd1cf6741e11fbab1367fa`](https://github.com/aaalshehre2024/klebsiella-amr-genomics/commit/d618942a6e0e218621cd1cf6741e11fbab1367fa), earlier inventories and the [previous root README](HISTORICAL_README_2026-11-13.md) remain traceable. They describe earlier evidence selections. The earlier README is preserved byte-for-byte, so its relative links assume its original repository-root location.

## License and citation

See the [scoped license](../LICENSE), [licensing status](LICENSING_STATUS.md), [`CITATION.cff`](../CITATION.cff) and [archival DOI guide](ARCHIVAL_DOI.md). The release URL and tag identify this deposit before any archival DOI is registered. A future DOI must identify the verified evidence version; do not substitute a journal article DOI or a concept DOI for that exact-version citation.
