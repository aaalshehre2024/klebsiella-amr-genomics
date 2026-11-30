SUPPLEMENTARY SUBMISSION PACKAGE
Current revision: 29 November 2026

Associated manuscript
Carbapenemase Gene Profiles and Virulence-Marker Co-Detection across Selected
Klebsiella pneumoniae SNP-Cluster Collections

START HERE
Kp_Supplementary_Information_2026-11-29.docx is the current editable supplement;
the matching PDF is its visually checked 22-page reading version. They contain
Tables S1-S16 (29 panels) and Supplementary Figures S1-S2. The 24 prior scientific
panels and both embedded figures are preserved. Tables S14-S15 are updated and
Table S16 is added. Main_Figure_1/ contains the replacement main-text Figure 1
and caption. The corrected main manuscript is not included or submitted by this
package; its author must incorporate the corrections and inspect the final export.

PRESERVED SOURCES AND NEW ADDENDUM
Source_archives/Kp_Updated_Results_Evidence_2026-11-08.zip = Supplementary Data S1.
Source_archives/Kp_Reviewer_Support_2026-11-14.zip = Supplementary Data S2.
Source_archives/Kp_Revision_QC_iucD_Audit_2026-11-15.zip = Supplementary Data S3.
These three ZIPs retain their exact previous bytes.
Source_archives/Kp_Final_Verification_and_Source_Composition_2026-11-29.zip =
Supplementary Data S4: corrected source composition, new Figure 1 source/plotting
scripts, and fresh verification reports/logs. Read its README after extraction.

CURRENT TABLES AND TRACEABILITY
publication_tables.json and Publication_Tables/ reproduce all displayed Word cells.
Tables/publication_source_index.json maps Tables S1-S16, Figures S1-S2 and main
Figure 1 to their evidence, scripts and verification scope. Tables/T16*.csv provide
integrated source composition, literal-value counts and exact affected records.
Current Tables/T01b_source_field_missingness.csv contains the correction below.
Its correction.json records all eight changed cells.

EXPLICIT CORRECTION
The old missingness dictionary counted 29 raw Location values reading
'missing: data agreement established pre-2023' as reported geography. These are
explicit missingness: corrected totals are 990 blanks, 137 explicit missingness
values and 19,214 reported values. Eight cells across four rows change. The old
T01b remains under Historical/Original_T01b_source_field_missingness_2026-11-22.csv.
Raw S1-S3 ZIPs are unchanged; AMR, virulence and typing endpoints are unchanged.
T16f identifies affected cells and T16g identifies all 29 PDTs. Country/territory
labels remain as exported. Reported collection-year bounds do not establish
retrieval dates, continuous sampling or geographic representativeness.

HISTORICAL AND CURRENT VERIFICATION
Historical Tables/source_map.json, verified_tables.json, source_member_manifest.csv
and verification_summary.json retain their 22 November scope. Prior document/index/
manifest records are under Historical/. They do not certify the revised package.
Original build_verified_tables.py reproduces the earlier T01b rule; the explicit
S4 correction script is authoritative for the current T01b. Read the scope notes
under Scripts/ and Tables/ before rerunning older preparation scripts.

Fresh S4 reports document six original pipeline stages, 38 byte-identical numerical
CSVs, four parsed-equal JSON summaries and four byte-identical figure-source CSVs.
The 218 checks apply to the archived 8 November Results text, not every sentence
in a later main manuscript. The 28 newer targeted assertions and S2/S3 rerun
comparisons have separate stated scopes. Document build/visual records are under
Verification/. File identity, numerical reproduction, visual quality and biological
interpretation are distinct checks.

REPRODUCE CURRENT SOURCE COMPOSITION
Extract S1 into a fresh directory. Run:
  python Scripts/build_source_composition_addendum.py --evidence /path/to/S1 --output /path/to/new-composition
  python Scripts/apply_source_composition_correction.py --original-file Historical/Original_T01b_source_field_missingness_2026-11-22.csv --composition /path/to/new-composition/T16_integrated_source_composition.csv --output /path/to/new-T01b.csv
To rebuild the revised supplementary Word content:
  python Scripts/update_supplement_2026-11-29.py --input Historical/Document_build_input_2026-11-22.docx --source-composition /path/to/new-composition --output /path/to/new-supplement.docx
The earlier Word is retained solely as a build input, not a current submission
document. See Scripts/README_update_supplement_2026-11-29.txt. Figure 1 derivation/
rendering commands are in extracted S4/Figure1/README.txt. Use new output paths.

LIMITS
This work recounts frozen metadata and archived annotations. It does not rerun
assembly, Kleborate/AMRFinderPlus, phenotype testing or phylogenetic reconstruction.
Original export-selection queries, retrieval dates and endpoint-decision timing
remain unestablished. No public GitHub release, journal submission or identification
of a later corrected main-manuscript version is claimed.

INTEGRITY
Current MANIFEST.csv lists payload filenames, sizes and SHA-256 values.
Current SHA256SUMS.txt covers payload and MANIFEST.csv, excluding itself.
The older 99-entry check applies only to the 22 November archive.
PACKAGE_CONTENT_VERIFICATION_2026-11-29.json documents checks on this staged
payload. An external ZIP-verification report records the final archive hash,
CRC and complete checksum verification after reopening. These identity checks
are separate from the scientific verification supplied in S4.
