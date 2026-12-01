#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Verify the fixed 1 December 2026 M_K5 rerun using only the standard library.

Reads the supplied ZIP in memory. No archive member is extracted or executed.
The recorded genome/reference hashes are provenance, not fresh sequence checks.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile


ARCHIVE_NAME = "M_K5_5413_PDG000000012_2539_rerun_2026-12-01.zip"
DEFAULT_ARCHIVE = Path(__file__).resolve().parents[1] / "source_data/2026-12-01_M_K5_rerun" / ARCHIVE_NAME
EXPECTED_SHA256 = "b82d4b41035a4de1e469735be5564b2a92236d2b5cee4ed296dd5634443758fd"
EXPECTED_BYTES = 871738
PREVIOUS_SHA256 = "c68001a342839521b44ea312c2220cc186138f616879b36404651c061013641d"
SOURCE_LABEL = "M_K5_5413_PDG000000012.2539"
PREFIX = "final_full_results/"
MAIN = "klebsiella_pneumo_complex_output.txt"
HAMR = "klebsiella_pneumo_complex_hAMRonization_output.txt"
HEX256 = re.compile(r"[0-9a-f]{64}\Z")
ASSEMBLY = re.compile(r"GC[AF]_[0-9]+\.[0-9]+\Z")


class VerificationError(ValueError):
    """The archive or a recorded scientific inventory is inconsistent."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise VerificationError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_relative(name: str) -> str:
    require(isinstance(name, str) and bool(name), "Empty member path")
    require("\\" not in name and "\x00" not in name, "Invalid member path")
    path = PurePosixPath(name)
    require(not path.is_absolute() and ".." not in path.parts, "Unsafe member path: " + name)
    require(path.as_posix() == name and name != ".", "Noncanonical member path: " + name)
    return name


def integer(value: str, label: str) -> int:
    require(isinstance(value, str) and re.fullmatch(r"[0-9]+", value) is not None,
            "Invalid nonnegative integer: " + label)
    return int(value)


def keyed(rows: list[dict], field: str, label: str) -> dict[str, dict]:
    result = {}
    for row in rows:
        key = row[field]
        require(bool(key) and key not in result, "Empty or repeated " + field + ": " + label)
        result[key] = row
    return result


def counts(values) -> dict:
    return dict(sorted(Counter(values).items()))


class Evidence:
    def __init__(self, archive: zipfile.ZipFile):
        self.archive = archive

    def read(self, name: str) -> bytes:
        return self.archive.read(PREFIX + safe_relative(name))

    def json(self, name: str):
        return json.loads(self.read(name).decode("utf-8-sig"))

    def table(self, name: str, expected_header: list[str] | None = None):
        text = self.read(name).decode("utf-8-sig")
        require("\x00" not in text, "NUL in table: " + name)
        parsed = list(csv.reader(io.StringIO(text), delimiter="\t", strict=True))
        require(bool(parsed), "Empty table: " + name)
        header, rows = parsed[0], [tuple(row) for row in parsed[1:]]
        require(bool(header) and all(header) and len(header) == len(set(header)),
                "Empty or repeated column: " + name)
        if expected_header is not None:
            require(header == expected_header, "Unexpected table header: " + name)
        require(all(len(row) == len(header) for row in rows), "Malformed table row: " + name)
        return header, rows, [dict(zip(header, row)) for row in rows]


def verify_repository_copies(archive_path: Path, archive: zipfile.ZipFile,
                             input_count: int, main_count: int, hamr_count: int,
                             distinct_count: int, st_distribution: dict) -> dict:
    """Check the repository's explanatory selection only for its default ZIP."""
    if archive_path.resolve() != DEFAULT_ARCHIVE.resolve():
        return {"performed": False,
                "reason": "Nondefault archive path; repository browsing copies and addendum were not inspected."}
    directory = DEFAULT_ARCHIVE.parent.resolve()
    manifest_bytes = (directory / "INPUT_MANIFEST.json").read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8-sig"))
    require(manifest["schema_version"] == 1 and manifest["supplied_date"] == "2026-12-01",
            "Unexpected repository input-manifest version or date")
    require(manifest["archive_filename"] == ARCHIVE_NAME and manifest["archive_bytes"] == EXPECTED_BYTES
            and manifest["archive_sha256"] == EXPECTED_SHA256, "Repository archive identity differs from fixed rerun")
    require(manifest["related_historical_submission_ids"] == ["P06", "P28"]
            and manifest["historical_archive_sha256"] == PREVIOUS_SHA256,
            "Repository historical-payload relationship mismatch")
    copies = manifest["exposed_archive_copies"]
    require(isinstance(copies, list) and len(copies) == 8, "Expected eight exposed native copies")
    paths, members = set(), set()
    for entry in copies:
        relative = safe_relative(entry["repository_relative_path"])
        member = safe_relative(entry["archive_member"])
        require(relative not in paths and member not in members, "Duplicate exposed-copy record")
        require(relative.startswith("native/") and member.startswith(PREFIX), "Unexpected exposed-copy location")
        paths.add(relative)
        members.add(member)
        local = directory.joinpath(*PurePosixPath(relative).parts)
        require(not local.is_symlink() and local.resolve().is_relative_to(directory), "Exposed copy leaves its directory")
        source_bytes, local_bytes = archive.read(member), local.read_bytes()
        require(len(source_bytes) == entry["bytes"] and sha256(source_bytes) == entry["sha256"],
                "Exposed-copy manifest differs from archive: " + relative)
        require(local_bytes == source_bytes, "Exposed native copy differs from archived bytes: " + relative)

    addendum_bytes = (directory / "Table_S02_M_K5_rerun_addendum.csv").read_bytes()
    parsed = list(csv.reader(io.StringIO(addendum_bytes.decode("utf-8-sig")), strict=True))
    require(len(parsed) == 2 and len(parsed[0]) == len(set(parsed[0])) and len(parsed[1]) == len(parsed[0]),
            "Expected one addendum row with unique column names")
    observed = dict(zip(parsed[0], parsed[1]))
    leading_count = max(st_distribution.values())
    leaders = "; ".join(f"{st} ({number})" for st, number in sorted(st_distribution.items()) if number == leading_count)
    expected = {
        "Declared historical source": "PDG000000012.2539",
        "Related historical submission IDs": "P06/P28",
        "Evidence version": "M_K5 rerun supplied 2026-12-01",
        "Listed inputs": str(input_count), "Kleborate result rows": str(main_count),
        "Detailed AMR annotation rows (raw)": str(hamr_count), "Leading ST and rows": leaders,
        "Detailed AMR exact-distinct rows": str(distinct_count),
    }
    require(observed == expected, "Repository Table S2 addendum differs from native output counts or provenance")
    return {"performed": True, "input_manifest_sha256": sha256(manifest_bytes),
            "exposed_archive_copies_checked": len(copies), "exposed_copies_equal_archived_bytes": True,
            "addendum_sha256": sha256(addendum_bytes), "addendum_rows_checked": 1,
            "addendum_counts_match_native_outputs": True}


def verify(archive_path: Path) -> dict:
    raw = archive_path.read_bytes()
    require(len(raw) == EXPECTED_BYTES, "Unexpected archive byte length")
    require(sha256(raw) == EXPECTED_SHA256, "Unexpected archive SHA-256; use the fixed supplied rerun")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        require(len(names) == len(set(names)), "Duplicate ZIP member names")
        for entry in entries:
            safe_relative(entry.filename)
            require(entry.filename.startswith(PREFIX) and not entry.is_dir(),
                    "Unexpected ZIP member location or directory")
            mode = stat.S_IFMT(entry.external_attr >> 16)
            require(mode in (0, stat.S_IFREG), "Nonregular ZIP member")
            require(not entry.flag_bits & 1, "Encrypted ZIP member")
        require(archive.testzip() is None, "ZIP CRC verification failed")
        evidence = Evidence(archive)

        _, _, checksum_rows = evidence.table("SHA256SUMS.tsv", ["file", "sha256"])
        checksum_map = keyed(checksum_rows, "file", "SHA256SUMS.tsv")
        require(len(checksum_map) == 66, "Expected 66 internal checksum entries")
        require({PREFIX + safe_relative(name) for name in checksum_map} ==
                set(names) - {PREFIX + "SHA256SUMS.tsv"}, "Incomplete internal checksum coverage")
        for name, row in checksum_map.items():
            require(HEX256.fullmatch(row["sha256"]) is not None, "Invalid checksum: " + name)
            require(sha256(evidence.read(name)) == row["sha256"], "Checksum mismatch: " + name)

        mh, mr, main = evidence.table(MAIN)
        hh, hr, hamr = evidence.table(HAMR)
        require(len(mh) == 117 and len(hh) == 32, "Unexpected main/hAMR column counts")
        require({"strain", "ST", "species", "species_match", "QC_warnings", "contig_count", "total_size"}
                <= set(mh), "Required main columns are absent")
        require({"Input_file_name", "Software_name", "Software_version", "Reference_database_name",
                 "Reference_database_version"} <= set(hh), "Required hAMR columns are absent")
        _, _, inputs = evidence.table("input_manifest.tsv",
                                     ["assembly", "sha256", "normalized_sha256", "contigs", "bases"])
        _, _, provenance = evidence.table("input_provenance.tsv",
                                         ["assembly", "source", "sha256", "normalized_sha256"])
        _, status_rows, statuses = evidence.table("assembly_status.tsv",
                                                  ["assembly", "status", "hamr_rows", "batch"])
        _, _, memberships = evidence.table("collection_membership.tsv", ["source_label", "assembly"])
        input_map = keyed(inputs, "assembly", "input manifest")
        main_map = keyed(main, "strain", "main output")
        provenance_map = keyed(provenance, "assembly", "input provenance")
        status_map = keyed(statuses, "assembly", "assembly status")
        membership_map = keyed(memberships, "assembly", "collection membership")
        input_ids = set(input_map)
        require(bool(input_ids) and all(ASSEMBLY.fullmatch(key) for key in input_ids),
                "Input identifiers must be versioned GCA/GCF assembly accessions")
        for label, mapping in (("main", main_map), ("provenance", provenance_map),
                               ("status", status_map), ("membership", membership_map)):
            require(set(mapping) == input_ids, "Input accession coverage differs: " + label)
        require(len(set(mr)) == len(mr), "Exact duplicate main rows")
        require(all(row["source_label"] == SOURCE_LABEL for row in memberships), "Source label mismatch")

        hamr_counts = Counter(row["Input_file_name"] for row in hamr)
        distinct_hamr = set(hr)
        hamr_id_column = hh.index("Input_file_name")
        distinct_counts = Counter(row[hamr_id_column] for row in distinct_hamr)
        require(set(hamr_counts) == input_ids, "AMR accession coverage differs from inputs")
        for key in sorted(input_ids):
            original, origin, result, state = input_map[key], provenance_map[key], main_map[key], status_map[key]
            for field in ("sha256", "normalized_sha256"):
                require(HEX256.fullmatch(original[field]) is not None, "Invalid recorded FASTA hash")
                require(original[field] == origin[field], "Manifest/provenance hash mismatch: " + key)
            require(integer(original["contigs"], key) == integer(result["contig_count"], key) > 0,
                    "Manifest/main contig count mismatch: " + key)
            require(integer(original["bases"], key) == integer(result["total_size"], key) > 0,
                    "Manifest/main base count mismatch: " + key)
            require(state["status"] == "analyzed", "Unexpected non-analyzed input: " + key)
            require(integer(state["hamr_rows"], key) == hamr_counts[key], "Per-assembly AMR count mismatch: " + key)

        _, _, source_zips = evidence.table("zip_inventory.tsv", ["zip_file", "genomic_FASTA_observations"])
        zip_map = keyed(source_zips, "zip_file", "source ZIP inventory")
        source_observations = Counter()
        for row in provenance:
            source, separator, member = row["source"].partition("::")
            require(bool(separator) and source in zip_map and bool(member), "Unresolved FASTA source provenance")
            safe_relative(member)
            require(row["assembly"] in PurePosixPath(member).parts,
                    "FASTA source member lacks its declared assembly directory")
            source_observations[source] += 1
        for name, row in zip_map.items():
            require(integer(row["genomic_FASTA_observations"], name) == source_observations[name],
                    "Source ZIP observation count mismatch")

        _, excluded_rows, _ = evidence.table("excluded_and_skipped.tsv",
                                             ["assembly", "status", "hamr_rows", "batch"])
        _, without_rows, _ = evidence.table("without_hamr_rows.tsv",
                                            ["assembly", "status", "hamr_rows", "batch"])
        require(excluded_rows == [row for row in status_rows if row[1] != "analyzed"],
                "Excluded/skipped list disagrees with assembly status")
        require(without_rows == [row for row in status_rows if row[1] == "analyzed" and int(row[2]) == 0],
                "Without-AMR list disagrees with assembly status")
        _, issue_rows, _ = evidence.table("input_issues.tsv", ["file", "issue"])
        require(not issue_rows, "Unresolved input issues remain")

        batch_names = sorted({name.split("/")[2] for name in names if name.startswith(PREFIX + "batch_evidence/")})
        require(batch_names == [f"batch_{number:04d}" for number in range(1, 11)], "Expected ten consecutive batches")
        combined_main, combined_hamr, seen_ids, batch_reports = [], [], set(), []
        nested_hashes = 0
        expected_nested = {"command.json", "kleborate.log", "out/" + MAIN, "out/" + HAMR}
        for batch in batch_names:
            folder = "batch_evidence/" + batch + "/"
            _, br, bd = evidence.table(folder + "out/" + MAIN, mh)
            _, ar, ad = evidence.table(folder + "out/" + HAMR, hh)
            ids = [row["strain"] for row in bd]
            require(len(ids) == len(set(ids)) and not seen_ids.intersection(ids), "Repeated assembly across batches")
            require(set(ids) == {row["Input_file_name"] for row in ad}, "Batch main/AMR coverage mismatch")
            for key in ids:
                require(status_map[key]["batch"] == batch, "Assembly batch assignment mismatch")
            seen_ids.update(ids)
            combined_main.extend(br)
            combined_hamr.extend(ar)
            verified = evidence.json(folder + "verified.json")
            require(verified["ids"] == ids, "Verified batch identifiers differ from native row order")
            require(set(verified["sha256"]) == expected_nested, "Unexpected nested checksum inventory")
            for member, expected in verified["sha256"].items():
                require(HEX256.fullmatch(expected) is not None and sha256(evidence.read(folder + member)) == expected,
                        "Nested batch hash mismatch: " + folder + member)
                nested_hashes += 1
            command = evidence.json(folder + "command.json")
            require(isinstance(command, list) and all(isinstance(value, str) for value in command),
                    "Invalid command provenance")
            require(command[:2] == ["kleborate", "-a"] and command.count("-o") == 1,
                    "Unexpected recorded Kleborate command")
            split = command.index("-o")
            require(command[split + 2:] == ["-p", "kpsc", "--trim_headers"], "Unexpected recorded analysis options")
            paths = command[2:split]
            require(all(path.endswith(".fna") for path in paths), "Unexpected command input filename")
            require([PurePosixPath(path).stem for path in paths] == ids, "Command inputs differ from native rows")
            output_path = PurePosixPath(command[split + 1])
            require(output_path.name == "out" and output_path.parent.name == verified["attempt"]
                    and output_path.parent.parent.name == batch, "Command attempt provenance mismatch")
            batch_reports.append({"batch": batch, "inputs": len(ids), "main_rows": len(br),
                                  "hamr_raw_rows": len(ar), "hamr_exact_distinct_rows": len(set(ar)),
                                  "hamr_assemblies": len({row["Input_file_name"] for row in ad})})
        require(nested_hashes == 40, "Expected 40 nested batch hash checks")
        require(seen_ids == input_ids, "Batches do not cover all inputs")
        require(combined_main == mr and combined_hamr == hr, "Combined native rows differ from ordered batch rows")

        st_distribution = counts(row["ST"] for row in main)
        _, _, st_rows = evidence.table("ST_counts.tsv", ["ST", "assembly_rows"])
        st_map = keyed(st_rows, "ST", "ST counts")
        require({key: integer(row["assembly_rows"], key) for key, row in st_map.items()} == st_distribution,
                "Archived ST counts disagree with native main rows")
        derived_qc = {
            "source_label": SOURCE_LABEL,
            "source_zip_files": str(len(source_zips)),
            "source_ZIPs_without_genomic_FASTA": str(sum(integer(row["genomic_FASTA_observations"], "ZIP count") == 0 for row in source_zips)),
            "unique_inputs": str(len(input_ids)), "analyzed_KpSC": str(len(main)),
            "excluded_KpSC_check": str(len(input_ids) - len(main)),
            "main_columns": str(len(mh)), "hamr_columns": str(len(hh)),
            "hamr_raw_rows": str(len(hr)), "hamr_exact_distinct_rows": str(len(distinct_hamr)),
            "analyzed_without_hamr_rows": str(len(without_rows)), "unresolved_staged_inputs": str(len(issue_rows)),
            "scope": "discovered FASTAs; expected collection size is not inferred from folder name",
        }
        _, _, qc_rows = evidence.table("final_qc.tsv", ["metric", "value"])
        qc_map = keyed(qc_rows, "metric", "final QC")
        require({key: row["value"] for key, row in qc_map.items()} == derived_qc,
                "Archived final_qc.tsv disagrees with independently derived inventory")

        environment = evidence.json("environment.json")
        workflow_hash = sha256(evidence.read("run_k5.py"))
        require(environment["workflow"] == workflow_hash, "Bundled workflow hash differs from environment record")
        require(environment["version"] == "Kleborate v3.2.4", "Unexpected recorded software version")
        annotation_versions = sorted({(row["Software_name"], row["Software_version"],
                                       row["Reference_database_name"], row["Reference_database_version"]) for row in hamr})
        require(annotation_versions == [("Kleborate", "3.2.4", "CARD", "3.2.9")], "Inconsistent annotation software/database labels")
        for component in ("kleborate", "kaptive"):
            require(isinstance(environment[component], dict) and bool(environment[component]), "Missing environment hash manifest")
            require(all(isinstance(value, str) and HEX256.fullmatch(value) for value in environment[component].values()),
                    "Invalid environment provenance hash")
        _, _, old_rows = evidence.table("excluded_prior_result.tsv",
                                        ["original_path", "retained_path", "bytes", "sha256", "reason"])
        require(len(old_rows) == 1 and old_rows[0]["sha256"] == PREVIOUS_SHA256
                and integer(old_rows[0]["bytes"], "previous archive") == 196536,
                "Historical damaged-archive exclusion is not documented as expected")
        repository_checks = verify_repository_copies(archive_path, archive, len(input_ids), len(mr),
                                                       len(hr), len(distinct_hamr), st_distribution)

        # PASS is assigned only after all checks above have completed.
        return {
            "schema_version": 1, "status": "PASS", "addendum_date": "2026-12-01", "source_label": SOURCE_LABEL,
            "scope": "Independent archive-integrity and native-output inventory verification of the supplied dated rerun; no supplied code is executed.",
            "archive": {"canonical_filename": ARCHIVE_NAME, "bytes": len(raw), "sha256": sha256(raw), "members": len(entries), "crc": "PASS"},
            "checks": {"internal_checksum_entries": len(checksum_map), "internal_checksums_passed": len(checksum_map),
                       "complete_payload_checksum_coverage": True, "nested_batch_hashes_passed": nested_hashes,
                       "manifest_and_output_accession_sets_equal": True, "per_assembly_AMR_counts_match": True,
                       "manifest_provenance_hashes_and_main_assembly_statistics_match": True,
                       "batch_accession_sets_disjoint": True, "combined_rows_equal_ordered_batch_rows": True,
                       "command_and_verified_identifiers_match": True, "archived_QC_and_ST_summaries_match": True},
            "inputs": {"manifest_rows": len(inputs), "unique_assembly_ids": len(input_ids),
                       "unique_recorded_byte_hashes": len({row["sha256"] for row in inputs}),
                       "unique_recorded_normalized_hashes": len({row["normalized_sha256"] for row in inputs}),
                       "source_ZIP_files": len(source_zips), "unresolved_input_issues": len(issue_rows)},
            "main": {"columns": len(mh), "rows": len(mr), "exact_distinct_rows": len(set(mr)), "unique_strains": len(main_map),
                     "ST_distribution": st_distribution, "species": counts(row["species"] for row in main),
                     "species_match": counts(row["species_match"] for row in main), "QC_warnings": counts(row["QC_warnings"] for row in main)},
            "hamr": {"columns": len(hh), "raw_rows": len(hr), "exact_distinct_rows": len(distinct_hamr),
                     "duplicate_excess_rows": len(hr) - len(distinct_hamr), "assemblies_covered": len(hamr_counts),
                     "assemblies_without_rows": len(input_ids - set(hamr_counts)),
                     "raw_rows_per_assembly_min": min(hamr_counts.values()), "raw_rows_per_assembly_max": max(hamr_counts.values()),
                     "distinct_rows_per_assembly_min": min(distinct_counts.values()), "distinct_rows_per_assembly_max": max(distinct_counts.values()),
                     "assemblies_with_exact_duplicate_rows": sum(hamr_counts[key] > distinct_counts[key] for key in hamr_counts)},
            "assembly_status": counts(row["status"] for row in statuses), "batches": batch_reports,
            "repository_checks": repository_checks,
            "provenance": {"recorded_software": environment["version"], "recorded_reference_database": "CARD 3.2.9",
                           "bundled_workflow_sha256": workflow_hash, "excluded_historical_archive_sha256": PREVIOUS_SHA256},
            "limits": [
                "The underlying FASTA files and external software/reference installations are not included; their recorded hashes are reconciled, not independently recomputed from sequence or reference bytes.",
                "The source label and discovered FASTA inventory do not establish historical input-set equivalence, an expected count of 5413, or independently verified PDS SNP-cluster membership.",
                "This is a newly supplied rerun addendum. It does not repair or relabel the preserved truncated P06/P28 payloads, or update frozen study-wide endpoints without separate accession-based integration.",
                "AMR row counts describe annotation observations. Completed outputs and archive checks do not establish absence of genome QC warnings, phenotypic validation, gene-copy counts, or clinical validity.",
            ],
        }


def write_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE,
                        help="The fixed supplied ZIP; the expected SHA-256 cannot be overridden")
    parser.add_argument("--report", type=Path, help="Optional deterministic JSON verification report")
    args = parser.parse_args()
    if args.report is not None and args.report.resolve() in {args.archive.resolve(), Path(__file__).resolve()}:
        print("Verification stopped: report path would overwrite an input or the verifier", file=sys.stderr)
        return 1
    try:
        report = verify(args.archive)
        if args.report is not None:
            write_report(args.report, report)
    except (OSError, ValueError, KeyError, TypeError, IndexError, csv.Error, zipfile.BadZipFile) as error:
        failure = {"schema_version": 1, "status": "FAIL", "reason": str(error)}
        if args.report is not None:
            try:
                write_report(args.report, failure)
            except OSError as report_error:
                print("Could not write failure report: " + str(report_error), file=sys.stderr)
        print(json.dumps(failure, sort_keys=True), file=sys.stderr)
        return 1
    print(json.dumps({"status": report["status"], "inputs": report["inputs"]["unique_assembly_ids"],
                      "main_rows": report["main"]["rows"], "hamr_raw_rows": report["hamr"]["raw_rows"],
                      "hamr_exact_distinct_rows": report["hamr"]["exact_distinct_rows"],
                      "ST_distribution": report["main"]["ST_distribution"],
                      "internal_checksums_passed": report["checks"]["internal_checksums_passed"],
                      "nested_batch_hashes_passed": report["checks"]["nested_batch_hashes_passed"],
                      "repository_checks_performed": report["repository_checks"]["performed"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
