# Supplementary Data S5 — integrated M_K5 revision, 1 December 2026

This separately dated revision integrates the verified M_K5 native output with the unchanged primary metadata. The primary cohort remains **20,341 PDT records**, with **3,114** original metadata-defined carbapenemase–virulence positives. The revised native inventory contains **18,470 distinct assembly versions** and supports **17,012 exact primary-cohort links**. Frozen Supplementary Data S1–S4 remain unchanged.

## Reviewer files

- [Complete S5 archive](Kp_M_K5_Integrated_Revision_2026-12-01_S5.zip) contains native-source provenance, analytical outputs, portable scripts, publication panels, changed-cell and caption registers, verification receipts and checksums.
- [Source index](SOURCE_INDEX.json) maps revised tables and Figure 2 to their evidence.
- [Verification report](VERIFICATION.json) records the pristine-baseline and integrated checks.
- [Manual cell changes](Manual_cell_change_register.csv) and [caption/note changes](Caption_and_note_change_register.csv) give the exact old and revised values.
- [Publication panels](Publication_Tables/) contain the panels used in this revision. Unaffected panels remain in the [frozen final deposit](../../release_data/2026-11-30_final/Publication_Tables/).
- Revised Figure 2: [PDF](Figure_2_Shared_ST11_Background.pdf), [PNG](Figure_2_Shared_ST11_Background.png), [SVG](Figure_2_Shared_ST11_Background.svg), and [source counts](Figure_2_source_counts.csv).
- [SHA256SUMS.txt](SHA256SUMS.txt) verifies the ZIP and exposed browsing copies.

## What changed

The supplied rerun contains **987 inputs**, **987 native main rows**, **20,138 raw detailed AMR annotation rows**, and **16,316 exact-distinct detailed rows**. All 987 assembly versions already occur in PDS000273025.16 within the primary metadata. One accession overlaps the frozen inventory with all 116 substantive native fields identical; retaining the frozen canonical row produces **986 additional exact links**. The integrated raw native inventory has **19,875 rows**.

Historical Table S2A continues to describe the original 34 submitted identifiers, including the truncated P06/P28 payload. Dated Table S2B records this new analysis separately. The new ZIP does not establish that the damaged historical payload was recovered, and its rows are not added to the 20,341-record primary denominator.

Linked original-endpoint positives increase to **2,847**. The typeable ST11/KL64/OL2α.1 subset in PDS000273025.16 becomes **2,333/4,810 (48.5%)** positive. Native/NCBI unflagged panel agreement becomes **16,770/17,012 (98.58%)**. All three original-endpoint records with NCBI `iucD=COMPLETE` now have exact native links; the strict whole-cohort endpoint remains three records.

## Reproduce

Extract the S5 ZIP and run its entry point against a repository checkout containing the frozen deposit and dated rerun:

```bash
unzip Kp_M_K5_Integrated_Revision_2026-12-01_S5.zip -d kp-s5
python kp-s5/Scripts/reproduce_revision.py --repository /path/to/klebsiella-amr-genomics --output /path/to/new-empty-directory
```

Python 3.10 or later, NumPy and Matplotlib are required. `--rerun /path/to/M_K5.zip` selects an explicitly located copy of the same fixed-hash source. The command verifies and reconstructs S1–S4 from repository chunks, reproduces pristine baselines, integrates the new native source, runs independent checks, and regenerates the revised publication panels and registers. It does not execute the M_K5 run script or rerun sequences.

Computational names containing `candidate` are retained workflow identifiers. They do not indicate a separate primary cohort or an unverified result. The original S1 plotting script also emits its historical Figure 1 during reproduction; retain the corrected final Figure 1 from the frozen final deposit.

## Source rights and citation

The source and license boundaries in the [repository LICENSE](../../LICENSE) and [licensing status](../../docs/LICENSING_STATUS.md) remain in force. The archive includes a source-rights note and preserves source notices; no blanket license is assigned to S5 or its third-party contents. Cite the immutable repository commit containing this dated directory together with the manuscript. No archival DOI is asserted here.
