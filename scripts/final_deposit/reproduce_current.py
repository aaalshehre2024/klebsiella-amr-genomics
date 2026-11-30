#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Reproduce the final source-composition correction and Figure 1 source data.

Run verify_deposit.py first. This entry point uses only Python's standard
library unless --render is selected; that option additionally needs matplotlib.
It preserves all frozen inputs and requires a new output directory.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from verify_deposit import (
    EXPECTED_PACKAGE_SHA256, check_identity, identity, require, safe_relative, write_json,
)


def validate_inputs(deposit: Path) -> dict:
    report = json.loads((deposit / "assets/BUILD_VERIFICATION.json").read_text(encoding="utf-8"))
    require(report.get("status") == "PASS", "The deposit has no passing build verification")
    require(report["package"]["sha256"] == EXPECTED_PACKAGE_SHA256, "Unexpected deposit identity")
    package_path = deposit / "assets" / str(safe_relative(report["package"]["filename"]))
    check_identity(package_path.read_bytes(), report["package"], "Master archive")
    # Check the extracted files actually consumed below, rather than relying
    # only on a report left from an earlier verification.
    import zipfile
    with zipfile.ZipFile(package_path) as master:
        for relative in ("Historical/Original_T01b_source_field_missingness_2026-11-22.csv",):
            require((deposit / "package" / relative).read_bytes() == master.read(relative),
                    "Extracted package input changed: " + relative)
    for label in ("S1", "S4"):
        archive_path = deposit / "assets" / report["source_archives"][label]["filename"]
        check_identity(archive_path.read_bytes(), report["source_archives"][label], label + " archive")
        with zipfile.ZipFile(archive_path) as archive:
            selected = [name for name in archive.namelist() if not name.endswith("/") and (
                label == "S4" or name.startswith("Inputs/current/") or
                name == "Tables/linkage/new_PDT_to_native_assembly_links.csv")]
            for relative in selected:
                safe_relative(relative)
                require((deposit / label / relative).read_bytes() == archive.read(relative),
                        "Extracted input changed: " + label + "/" + relative)
    return report


def execute(script: Path, arguments: list[str], log: Path) -> None:
    result = subprocess.run([sys.executable, str(script), *arguments],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            encoding="utf-8", check=False)
    log.write_text(result.stdout, encoding="utf-8")
    require(result.returncode == 0, "Reconstruction failed; see " + log.name)


def reproduce(deposit: Path, output: Path, render: bool) -> dict:
    require(not output.exists(), "Choose a new output directory; existing paths are never overwritten")
    require(not output.is_relative_to(deposit), "Choose an output directory outside the verified deposit")
    build = validate_inputs(deposit)
    output.mkdir(parents=True)
    logs = output / "logs"
    logs.mkdir()
    s1, s4 = deposit / "S1", deposit / "S4"
    composition, figure, correction = output / "source_composition", output / "Figure1_sources", output / "corrected_table"
    commands = [
        (s4 / "Scripts/build_source_composition_addendum.py",
         ["--evidence", str(s1), "--output", str(composition)], "source_composition.log"),
        (s4 / "Figure1/derive_figure1_sources.py",
         ["--evidence", str(s1), "--output", str(figure)], "Figure1_sources.log"),
        (s4 / "Scripts/apply_source_composition_correction.py",
         ["--original-file", str(deposit / "package/Historical/Original_T01b_source_field_missingness_2026-11-22.csv"),
          "--composition", str(composition / "T16_integrated_source_composition.csv"),
          "--output", str(correction / "T01b_source_field_missingness.csv")], "T01b_correction.log"),
    ]
    for script, arguments, log in commands:
        execute(script, arguments, logs / log)

    comparisons = []
    expected_outputs = {
        "source_composition": ["INPUT_MANIFEST.csv", "OUTPUT_SHA256SUMS.txt",
            "SOURCE_COMPOSITION_VERIFICATION.json", "T16_integrated_source_composition.csv",
            "T16a_location_value_counts.csv", "T16b_country_territory_counts.csv",
            "T16c_BioProject_counts.csv", "T16d_collection_date_values.csv",
            "T16e_missing_location_values.csv", "T16f_missingness_cell_corrections.csv",
            "T16g_reclassified_missing_location_records.csv"],
        "Figure1_sources": ["focal_record_membership.csv", "input_manifest.csv",
            "panel_A_collections.csv", "panel_B_allele_profiles.csv", "panel_C_accessory_markers.csv",
            "panel_D_triple_records.csv", "source_provenance.json"],
        "corrected_table": ["T01b_source_field_missingness.correction.json", "T01b_source_field_missingness.csv"],
    }
    references = {"source_composition": s4 / "Source_composition",
                  "Figure1_sources": s4 / "Figure1", "corrected_table": deposit / "package/Tables"}
    for group, expected in expected_outputs.items():
        directory = output / group
        require({path.name for path in directory.iterdir()} == set(expected),
                "Unexpected reconstruction output inventory: " + group)
        for name in sorted(expected):
            data = (directory / name).read_bytes()
            require(data == (references[group] / name).read_bytes(),
                    "Reproduced file differs from frozen reference: " + group + "/" + name)
            comparisons.append({"file": group + "/" + name,
                                "byte_identical_to_frozen_reference": True, **identity(data)})
    require(len(comparisons) == 20, "Unexpected reconstruction comparison count")
    render_report = {"requested": render, "performed": False}
    if render:
        execute(s4 / "Figure1/render_figure1.py",
                ["--sources", str(figure), "--output", str(output / "Figure1_rendered")],
                logs / "Figure1_render.log")
        rendered = output / "Figure1_rendered"
        names = ("Figure_1_corrected.pdf", "Figure_1_corrected.png", "Figure_1_corrected.svg")
        for name in names:
            require((rendered / name).is_file() and (rendered / name).stat().st_size > 0,
                    "Figure rendering output missing: " + name)
        render_report = {"requested": True, "performed": True, "files": list(names),
                         "scope": "Rendering completed; binary metadata may differ by environment. Numerical source identity is verified separately; no new visual QA is claimed."}
    report = {
        "schema_version": 1,
        "status": "PASS",
        "scope": "Re-execution of the final source-composition builder, explicit T01b correction and Figure 1 source derivation against the frozen inputs; exact-byte comparison of all 20 outputs.",
        "source_package": {"filename": build["package"]["filename"],
                           "bytes": build["package"]["bytes"], "sha256": build["package"]["sha256"]},
        "scripts_completed": [str(script.relative_to(deposit)) for script, _, _ in commands],
        "comparisons_checked": len(comparisons), "byte_identical": len(comparisons),
        "comparisons": comparisons, "rendering": render_report,
        "limits": [
            "This entry point does not rerun the complete base pipeline, S2/S3 audits or the archived 218-claim ledger.",
            "Successful earlier pipeline and audit reports are retained inside S4 with their exact stated scopes.",
            "The 218-check ledger concerns the archived 8 November Results text, not the later author-corrected manuscript.",
            "No genome assembly, sequence reannotation, phenotype testing, phylogenetic reconstruction or new biological validation is performed.",
        ],
    }
    write_json(output / "REPRODUCTION_VERIFICATION.json", report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deposit", type=Path, required=True,
                        help="Output directory produced by verify_deposit.py")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--render", action="store_true", help="Also render Figure 1 using matplotlib")
    args = parser.parse_args()
    result = reproduce(args.deposit.resolve(), args.output_dir.resolve(), args.render)
    print(json.dumps({"status": result["status"], "comparisons_checked": result["comparisons_checked"],
                      "byte_identical": result["byte_identical"], "rendered": result["rendering"]["performed"]},
                     sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        print("Current reconstruction failed: " + str(error), file=sys.stderr)
        sys.exit(1)
