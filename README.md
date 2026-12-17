# Klebsiella AMR genomics — evidence deposit and integrated revision

Frozen research evidence and reconstruction tools for **Carbapenemase Gene Profiles and Virulence-Marker Co-Detection across Selected Klebsiella pneumoniae SNP-Cluster Collections**.

This deposit preserves the 29 November 2026 supplementary package, including **Supplementary Data S1–S4**, the final publication source index, corrected Figure 1 materials, source-composition corrections and verification records. The frozen S1–S4 version is **1.0.0**, with tag **`kp-final-deposit-2026-11-30-v1.0.0`**. The separately dated S5 revision below provides the affected updated analyses.

## Profile-stratified audit (Supplementary Data S7) — 17 December 2026

The [S7 directory](release_addenda/2026-12-17_S7/) preserves the reviewed profile-stratification package supporting main-text Table 4. It contains the 20,341-record audit, profile-specific eligible denominators and co-detection counts, reconstruction script, source manifest and verification reports. The [named S7 release asset](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/download/kp-final-deposit-2026-11-30-v1.0.0/KP_Profile_Reproducibility_Package_2026-12-17.zip) is accompanied by its SHA-256 checksum. S7 is a separately dated addition to the existing release; the original tag and earlier archive bytes retain their original scope.

## Release addenda (Supplementary Data S5 and S6) — 2 December 2026

The [dated addenda guide](release_addenda/2026-12-02_S5_S6/) identifies the separate **S5 and S6 ZIP assets** on the [existing release page](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0). S5 supplies the integrated M_K5 revision described below. S6 supplies the post hoc *iucD* record/reference audit, controlled nucleotide-only AMRFinderPlus reanalysis, targeted locus evidence for six selected exact assembly versions, and Table S17 panels A–D.

The original release tag and complete S1–S4 package keep their original scope. Download the named S5/S6 assets separately; the tag's automatic source ZIP does not include these later additions. The archives retain their original bytes, with separate checksums and a public-download verification receipt covering both. Embedded availability statements describe the archives' pre-deposition state.

## Integrated revision (Supplementary Data S5) — 1 December 2026

The [dated S5 package](analysis_revisions/2026-12-01_M_K5_integration/) incorporates the supplied M_K5 rerun into the existing study by exact assembly accession.version. All 987 rerun assemblies match existing records in PDS000273025.16. One was already represented by an identical substantive native result; 986 acquire their first native link.

The integrated inventory contains **19,875 native rows, 18,470 distinct assembly versions and 17,012 exactly linked primary records**. The primary **20,341 records**, their **16,409 populated virulence fields** and the original **3,114 endpoint-positive records** are unchanged. Updated linked analyses include shared-ST11 comparisons, QC sensitivity, paired iucD annotations and selected-panel agreement. S5 supplies the revised publication-table panels, a cell-level change register, a source index, Figure 2, portable reconstruction scripts and independent verification.

S5 is a separately dated analysis revision and is listed as a later supplementary asset on the v1.0.0 release. It is not part of the original tagged source tree or complete S1–S4 package and does not replace the original S1–S4 archive bytes. Use S5 for the affected revised linked results, and S4 for the corrected Figure 1 and location-missingness classification. The revision directory explains how to download and reproduce the integrated results from a repository checkout.

## M_K5 source rerun — 1 December 2026

A [complete M_K5 rerun package and verified inventory](source_data/2026-12-01_M_K5_rerun/) is now available for the source associated with the previously unavailable P06/P28 group. It contains **987 inputs, 987 main Kleborate results and 20,138 raw detailed-AMR rows** (16,316 exact-distinct rows); all 987 main results are ST11. The new ZIP, input manifest, native result browsing copies, batch evidence and independent verification are documented in the addendum.

These are newly generated results. The original truncated P06 archive and its identical P28 reupload remain historical records. The frozen v1.0.0 S1–S4 release, its Table S2 and its manuscript-wide results retain their original scope. The [dated inventory row](source_data/2026-12-01_M_K5_rerun/Table_S02_M_K5_rerun_addendum.csv) supplies the rerun counts explicitly; the separate S5 revision above documents their accession-level reconciliation and effect on study results.

## Reviewer entry point

For S6 and the separately added release downloads, start with the [S5/S6 addenda guide](release_addenda/2026-12-02_S5_S6/) and the named release ZIP assets. Then use the source-specific entry points below.

1. Open the [S5 integrated revision](analysis_revisions/2026-12-01_M_K5_integration/) for the current affected linked analyses, revised publication panels, Figure 2 and reconstruction command.
2. Open the [frozen S1–S4 release](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0) for the original downloadable assets and verification results.
3. Read the [final deposit guide](docs/FINAL_DEPOSIT.md) for the original file map, commands and verification scope.
4. Inspect the frozen [publication source index](release_data/2026-11-30_final/publication_source_index.json), corrected [Figure 1 sources](release_data/2026-11-30_final/Figure1/) and [source-composition materials](release_data/2026-11-30_final/Source_composition/), together with the S5 source index identifying the revised outputs.

The source index preserves its original schema: its paths are relative to the **extracted complete supplementary package**, where the canonical index is `Tables/publication_source_index.json`. The exposed repository copy provides convenient browsing; its internal paths are not relative to its browsing location.

## What is deposited

| Material | Original filename | Purpose |
|---|---|---|
| Complete frozen S1–S4 package | `Kp_Submission_Supplementary_Package_2026-11-29.zip` | S1–S4, publication tables, corrected figures, source index, scripts, dated supplementary documents and verification records |
| Supplementary Data S1 | `Kp_Updated_Results_Evidence_2026-11-08.zip` | Original frozen analysis, metadata exports, archived native outputs and exact-accession linkage evidence |
| Supplementary Data S2 | `Kp_Reviewer_Support_2026-11-14.zip` | Reviewer-support analyses and audits |
| Supplementary Data S3 | `Kp_Revision_QC_iucD_Audit_2026-11-15.zip` | QC sensitivity and *iucD* revision audits |
| Supplementary Data S4 | `Kp_Final_Verification_and_Source_Composition_2026-11-29.zip` | Source-composition correction, reproducible Figure 1 sources and additional verification records |
| Supplementary Data S5 | `Kp_M_K5_Integrated_Revision_2026-12-01_S5.zip` | Separately dated M_K5 integration, revised linked analyses and publication panels, Figure 2, portable reconstruction and independent checks |
| Supplementary Data S6 | `Kp_iucD_Annotation_Audit_2026-12-02_S6.zip` | Separately dated post hoc *iucD* record/reference audit, controlled nucleotide-only reanalysis, targeted six-assembly locus evidence and Table S17 |

The original ZIP bytes are preserved. Repository storage uses binary parts of the complete package with an [input manifest](release_data/2026-11-30_final/INPUT_MANIFEST.json); the verification command below reconstructs the original ZIP. Separate S1–S4 downloads and the complete ZIP are the intended release assets. Consult the release asset list to confirm publication and availability.

The complete ZIP is **36,379,940 bytes**, with SHA-256:

```text
bd6c652a0b0f55e441e8c8aba1ce6751b172ff0212451cea0213afbf6bcc7e87
```

## Verify and reconstruct

Run from the repository root with Python 3.10 or later:

```bash
python3 scripts/final_deposit/verify_deposit.py --output-dir local_outputs/final-deposit
python3 scripts/final_deposit/reproduce_current.py --deposit local_outputs/final-deposit --output-dir local_outputs/final-reproduction
```

The first command checks file identity and reconstructs/extracts the preserved package. The second reruns the current source-composition correction and Figure 1 source derivation from the frozen inputs. Matching file hashes establishes identity; matching recalculated outputs supports the stated numerical reconstruction.

To render Figure 1 as well, install `matplotlib` in your Python environment and add `--render` to the second command. Use a fresh output directory for a separate run. Rendering may vary in embedded metadata between environments; the numerical source tables are the comparison target.

The [deposit guide](docs/FINAL_DEPOSIT.md) explains how these commands relate to the more extensive archived verification reports. They do not rerun genome assembly, Kleborate/AMRFinderPlus, laboratory phenotype testing or phylogenetic inference.

## Interpretation and version scope

The current source-composition correction treats **29** exported Location values reading `missing: data agreement established pre-2023` as explicit missingness. The corrected totals are **990 blanks, 137 explicit missingness values and 19,214 reported values**. The package retains the previous table and identifies the eight corrected cells and affected records. Source records and the original S1–S3 archives are unchanged; the correction does not change the archived AMR, virulence or typing endpoints. See [correction evidence](release_data/2026-11-30_final/Source_composition/) and the [corrected missingness table](release_data/2026-11-30_final/Tables/T01b_source_field_missingness.csv).

The Word/PDF documents inside the preserved package are **dated snapshots**. They do not identify the author's latest corrected submission, and this deposit does not certify that later manuscript text. Statements inside archived READMEs and reports describe their original build dates and scopes. Current publication status is shown on the versioned GitHub release.

Versioned SNP-cluster accessions identify the frozen collections. Collection membership and archived annotations do not establish population prevalence, direct transmission, plasmid co-location, intact functional genes or clinical validation. Missing information and technical warnings must not be treated as biological absence.

## Historical provenance

The [previous root README](docs/HISTORICAL_README_2026-11-13.md), [13 November source inventory](source_data/2026-11-13_existing_analysis/README.md) and older `audits/` folders remain available as historical records. The preserved README's relative links use their original repository-root context.

Earlier public snapshot: [`d618942a6e0e218621cd1cf6741e11fbab1367fa`](https://github.com/aaalshehre2024/klebsiella-amr-genomics/commit/d618942a6e0e218621cd1cf6741e11fbab1367fa). Its contents and earlier denominators should be interpreted within that snapshot's scope. Use the versioned final deposit and its source index for the S1–S4 evidence map.

## Citation and reuse

[`CITATION.cff`](CITATION.cff) describes the evidence deposit and dated S5/S6 addenda. Cite the exact repository commit and named dated archives alongside the frozen S1–S4 release. The tag alone identifies the earlier source tree; release-added assets are separately identified by filename and SHA-256. No archival DOI is asserted; [the DOI guide](docs/ARCHIVAL_DOI.md) explains how to archive exact assets and cite a version-specific DOI when registered.

The MIT license applies only to the **new deposit tools, release workflow and reviewer documentation explicitly listed in [LICENSE](LICENSE)**. Preserved archives, historical analytical code and third-party material retain their existing terms. See [licensing status](docs/LICENSING_STATUS.md) for the scope and source-material distinctions.
