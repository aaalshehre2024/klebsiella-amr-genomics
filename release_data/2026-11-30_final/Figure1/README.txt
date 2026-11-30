FIGURE 1 REBUILD — 29 NOVEMBER 2026

Purpose
Replace the clipped Figure 1 in Kn_manuscript_AA(5).pdf with a legible, reproducible four-panel figure. All panel values were derived from the frozen 17-export metadata and the retained exact assembly-version crosswalk. No sequences were reannotated and no new biological inference was introduced.

Publication files
- Figure_1_corrected.pdf: vector figure, 180 × 154 mm.
- Figure_1_corrected.svg: vector alternative.
- Figure_1_corrected.png: 600 dpi raster alternative.
- Figure_1_caption.txt: suggested standalone caption; italicize gene symbols in the manuscript.

To regenerate the image from the four small included source CSVs
  python render_figure1.py --sources . --output .
Requires Python 3 and matplotlib.

To regenerate source CSVs from the full frozen evidence package
  python derive_figure1_sources.py --evidence /path/to/extracted/evidence --output .
Requires Python 3 standard library only. The evidence root must contain Inputs/current/*.tsv and Tables/linkage/new_PDT_to_native_assembly_links.csv. These large original inputs remain in Supplementary Data S1; this folder contains their hashes in input_manifest.csv.

Traceability
- panel_A_collections.csv: five co-positive collections, numerators and denominators.
- panel_B_allele_profiles.csv: five exact selected-target combinations among 317 focal two-group records.
- panel_C_accessory_markers.csv: overlapping marker counts among the 306 dominant-profile records.
- panel_D_triple_records.csv: exact identifiers, target symbols and typing for the two three-group records.
- focal_record_membership.csv: all 319 focal co-positive record memberships and key gene calls.
- input_manifest.csv: hashes of all 17 frozen exports and the original linkage CSV.
- source_provenance.json: source scope and record counts.
- validation.json: rebuild environment and visual-inspection scope.

This new rendering script reconstructs the replacement figure. It does not claim to recover the unavailable script for the previous embedded layout. PDF/SVG metadata may differ between reruns; the source counts and visual contents are deterministic.

Recommended manuscript edits after incorporating this replacement and packaging this folder with the submitted supplement
Methods 4.10: “The final four-panel Figure 1 was generated from archived panel-source CSV files using the supplied rendering script. A separate source-derivation script regenerates those CSV files from the frozen exports and exact assembly-version crosswalk. Record-level memberships and input checksums are provided with the figure.”
Methods 4.11: Remove the obsolete final sentence referring to an unavailable Figure 1 layout script.
Appendix A: Replace the paragraph beginning “The current four-panel Figure 1 image and extraction provenance…” with the actual submitted relative path to this Figure 1 package.

The corrected full manuscript itself must be re-exported without comments/markup and inspected after the replacement is inserted.
