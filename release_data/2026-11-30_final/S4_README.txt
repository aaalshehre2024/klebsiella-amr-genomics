SUPPLEMENTARY DATA S4: FINAL VERIFICATION AND SOURCE COMPOSITION
Prepared 29 November 2026

PURPOSE
This addendum supplies corrected source-composition summaries, a reproducible
replacement main Figure 1 and fresh verification records. The primary frozen
cohort remains 20,341 versioned PDT records from 17 exports. Original S1-S3 source
ZIPs remain unchanged and are supplied in the full supplementary submission
package. They are not duplicated here.

CONTENTS
Source_composition/: integrated 17-collection composition, original location/date/
project value counts, exact 29-record correction register, affected cells and
input/output identity records.
Scripts/build_source_composition_addendum.py: regenerates these composition
outputs from an extracted Supplementary Data S1 and its exact linkage table.
Scripts/apply_source_composition_correction.py: updates a copied T01b table from
regenerated T16, preserving all columns except the two documented count columns.
Figure1/: final PDF/SVG/PNG, caption, four panel-source CSVs, all 319 focal record
memberships, input hashes, source-derivation and rendering scripts.
Verification/: fresh pipeline reports, actual run logs, old-text audit ledger,
newer targeted table-recount evidence, S2/S3 rerun comparisons and independent
numerical reparse results.

EXPLICIT CORRECTION
The raw Location field contains 29 literal values:
  missing: data agreement established pre-2023
The earlier S2 missingness dictionary classified those nonblank values as reported
geography. The corrected rule treats every case-insensitive 'missing:' prefix as
explicit missingness. Overall counts are 990 blank, 137 explicit missingness and
19,214 reported values. Eight cells in four collection rows change. The 29 PDTs
and all before/after cells are supplied. No raw metadata, original source ZIP,
AMR/virulence endpoint or typing assignment is silently changed. This addendum
supersedes the earlier S2/Table T01b classification only for those 29 records.
All other earlier results retain their stated scopes.

SOURCE COMPOSITION
Country/territory labels are trimmed prefixes before the first colon in exported
Location values. Synonyms are retained as separate source labels. Dates preserve
years explicitly recorded in partial dates, dates, timestamps and interval
endpoints. Missing components are not imputed. Reported collection-year bounds
are not retrieval dates and do not demonstrate continuous or representative
sampling. All 20,341 BioProject fields are populated with recognized accessions;
there are 1,168 distinct projects. Project totals by collection are not additive.

FRESH VERIFICATION SCOPE
The archived current pipeline was rerun: six stages completed, 38 numerical CSVs
matched byte-for-byte, four JSON summaries matched by parsed content and four
figure-source CSVs matched byte-for-byte. The separate 218-check audit again
passed against the 8 November Results text identified by its own SHA-256. These
218 checks DO NOT certify every sentence of Kn_manuscript_AA(5).pdf. That current
PDF is identified separately as the review input. The 22 November table script
again passed 28 targeted frozen-data assertions; 26 scientific CSVs plus its
source-member manifest matched. S2/S3 comparisons and an independent current
numerical reparse are supplied with their narrower scopes. Successful repetition
of the earlier missingness algorithm did not establish completeness of that rule;
the 29-record correction above is therefore reported separately.

The 132/139/99 historical checksum counts in the fresh report refer respectively
to the original current archive, previous supplement and 22 November package.
They do not certify a modified final package. Use this addendum's new MANIFEST.csv
and SHA256SUMS.txt for its contents. The full final package has its own manifests.
Paths embedded in preserved run reports may identify their original generation
environment. The folder structure above locates the delivered reports. The source
composition correction report is Source_composition/SOURCE_COMPOSITION_VERIFICATION.json.
S2/S3 output checksum lists describe complete rerun output sets; only their reports
and identity manifests are retained here. Original output data remain in S2/S3.

REPRODUCE THE CORRECTION
Extract S1 into a working directory containing Inputs/current and Tables/linkage.
Run:
  python Scripts/build_source_composition_addendum.py --evidence /path/to/S1 --output /path/to/new-composition
For the corrected current T01b table, using the historical template in the full
submission package:
  python Scripts/apply_source_composition_correction.py --original-file /path/to/Historical/Original_T01b_source_field_missingness_2026-11-22.csv --composition /path/to/new-composition/T16_integrated_source_composition.csv --output /path/to/new-T01b.csv
See Figure1/README.txt for independent source-derivation and rendering commands.

LIMITS
This work recounts frozen annotations and archived outputs. It does not rerun
assembly, Kleborate, AMRFinderPlus, phenotype experiments or phylogenetic
reconstruction. It does not recover original selection queries, retrieval dates
or endpoint-prespecification evidence. Figure1 reconstructs the new replacement
layout and does not claim recovery of the prior missing plotting script. This
package is not itself a public GitHub release or journal submission. The corrected
main manuscript still requires author incorporation, clean export and review.

INTEGRITY
MANIFEST.csv lists all payload files, their sizes and SHA-256 values.
SHA256SUMS.txt covers payload files and MANIFEST.csv, excluding itself.
An external ZIP verification report records the final archive hash, ZIP CRC and
verification of all these checksum entries after reopening the archive.
