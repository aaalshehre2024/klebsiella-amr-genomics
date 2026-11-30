#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Reconstruct and verify the unchanged final supplementary deposit.

Uses Python's standard library. The output directory must not already exist.
Verification establishes file identity and archive/index coverage; scientific
reconstruction has a separate entry point, reproduce_current.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import stat
import sys
import zipfile
from pathlib import Path, PurePosixPath


REPOSITORY = Path(__file__).resolve().parents[2]
DEPOSIT_PATH = "release_data/2026-11-30_final"
MANIFEST_PATH = DEPOSIT_PATH + "/INPUT_MANIFEST.json"
EXPECTED_PACKAGE_SHA256 = "bd6c652a0b0f55e441e8c8aba1ce6751b172ff0212451cea0213afbf6bcc7e87"
S2_ROOT = "Kp_Reviewer_Support_2026-11-14"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def identity(data: bytes) -> dict:
    return {"bytes": len(data), "sha256": digest(data)}


def check_identity(data: bytes, expected: dict, label: str) -> dict:
    actual = identity(data)
    require(actual["bytes"] == expected["bytes"], label + ": byte count mismatch")
    require(actual["sha256"] == expected["sha256"], label + ": SHA-256 mismatch")
    return actual


def safe_relative(value: str) -> PurePosixPath:
    require(isinstance(value, str) and bool(value), "Empty relative path")
    require("\\" not in value and "\x00" not in value, "Invalid relative path: " + value)
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts, "Unsafe relative path: " + value)
    require(path.parts and path.parts[0] != "", "Invalid relative path: " + value)
    return path


def local_path(root: Path, value: str) -> Path:
    relative = safe_relative(value)
    result = root.joinpath(*relative.parts)
    require(result.resolve().is_relative_to(root.resolve()), "Path leaves its root: " + value)
    return result


def zip_inventory(archive: zipfile.ZipFile) -> set[str]:
    entries = archive.infolist()
    names = [entry.filename for entry in entries]
    require(len(names) == len(set(names)), "Archive contains duplicate member names")
    for entry in entries:
        safe_relative(entry.filename)
        require(not stat.S_ISLNK(entry.external_attr >> 16), "Archive contains a symbolic link")
    return {entry.filename for entry in entries if not entry.is_dir()}


def inspect_zip(archive: zipfile.ZipFile) -> dict:
    names = zip_inventory(archive)
    bad = archive.testzip()
    require(bad is None, "ZIP CRC failed: " + str(bad))
    return {"files": len(names), "zip_crc": "PASS", "duplicate_members": 0}


def checksum_entries(data: bytes) -> list[tuple[str, str]]:
    result = []
    for line in data.decode("utf-8-sig").splitlines():
        if not line.strip():
            continue
        fields = line.split(None, 1)
        require(len(fields) == 2 and re.fullmatch(r"[0-9a-f]{64}", fields[0]) is not None,
                "Invalid SHA-256 checksum line")
        name = fields[1].lstrip(" *")
        safe_relative(name)
        result.append((fields[0], name))
    require(len({name for _, name in result}) == len(result), "Duplicate checksum member")
    return result


def verify_sums(archive: zipfile.ZipFile, checksum_path: str,
                prefix: str = "", additional_unlisted: tuple[str, ...] = ()) -> dict:
    names = zip_inventory(archive)
    entries = checksum_entries(archive.read(prefix + checksum_path))
    for expected_hash, name in entries:
        require(digest(archive.read(prefix + name)) == expected_hash,
                "Checksum mismatch: " + prefix + name)
    scoped_names = {name[len(prefix):] for name in names if name.startswith(prefix)}
    covered = {name for _, name in entries} | {checksum_path} | set(additional_unlisted)
    require(scoped_names == covered, "Incomplete checksum coverage: " + prefix + checksum_path)
    return {"entries_checked": len(entries), "passed": len(entries),
            "complete_coverage": True}


def verify_manifest(archive: zipfile.ZipFile) -> dict:
    rows = list(csv.DictReader(io.StringIO(archive.read("MANIFEST.csv").decode("utf-8-sig"))))
    names = [row["path"] for row in rows]
    require(len(names) == len(set(names)), "Duplicate payload manifest path")
    for row in rows:
        safe_relative(row["path"])
        check_identity(archive.read(row["path"]),
                       {"bytes": int(row["bytes"]), "sha256": row["sha256"]},
                       row["path"])
    require(set(names) == zip_inventory(archive) - {"MANIFEST.csv", "SHA256SUMS.txt"},
            "Payload manifest does not cover the exact archive inventory")
    return {"payload_entries_checked": len(rows), "complete_coverage": True}


def read_member_chain(archive: zipfile.ZipFile, chain: list[str]) -> bytes:
    require(isinstance(chain, list) and bool(chain), "Empty archive member chain")
    safe_relative(chain[0])
    data = archive.read(chain[0])
    for member in chain[1:]:
        safe_relative(member)
        with zipfile.ZipFile(io.BytesIO(data)) as nested:
            zip_inventory(nested)
            data = nested.read(member)
    return data


def extract_checked(archive: zipfile.ZipFile, target: Path) -> None:
    zip_inventory(archive)
    require(not target.exists(), "Extraction directory already exists: " + target.name)
    target.mkdir(parents=True)
    for entry in archive.infolist():
        path = local_path(target, entry.filename)
        if entry.is_dir():
            path.mkdir(parents=True, exist_ok=True)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as source, path.open("xb") as destination:
                shutil.copyfileobj(source, destination)


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8")


def build(output: Path) -> dict:
    require(not output.exists(), "Choose a new output directory; existing paths are never overwritten")
    manifest_bytes = (REPOSITORY / MANIFEST_PATH).read_bytes()
    manifest = json.loads(manifest_bytes)
    require(manifest.get("schema_version") == 1, "Unsupported input manifest schema")
    package = manifest["package"]
    filename = package["filename"]
    require(safe_relative(filename).name == filename, "Package filename must be a basename")
    require(package["sha256"] == EXPECTED_PACKAGE_SHA256, "Unexpected frozen package identity")
    require(set(manifest["source_archives"]) == {"S1", "S2", "S3", "S4"},
            "Exactly S1-S4 must be supplied")
    parts = manifest["parts"]
    require(parts and len({part["path"] for part in parts}) == len(parts), "Invalid part inventory")
    require(sum(part["bytes"] for part in parts) == package["bytes"], "Part byte totals mismatch")
    output.mkdir(parents=True)
    assets = output / "assets"
    assets.mkdir()
    package_path = assets / filename
    with package_path.open("xb") as destination:
        for part in parts:
            data = local_path(REPOSITORY / DEPOSIT_PATH, part["path"]).read_bytes()
            check_identity(data, part, part["path"])
            blob_hash = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
            require(blob_hash == part["git_blob_sha1"], "Git blob identity mismatch: " + part["path"])
            destination.write(data)
    check_identity(package_path.read_bytes(), package, filename)
    report = {
        "schema_version": 1,
        "status": "PASS",
        "scope": "Unchanged archive reconstruction, byte identity, CRC, checksum/manifest coverage and source-index traceability. Scientific reconstruction is reported separately.",
        "input_manifest": {"repository_path": MANIFEST_PATH, **identity(manifest_bytes)},
        "parts": {"count": len(parts), "sha256_and_git_blob_checks_passed": len(parts)},
        "package": {"filename": filename, **identity(package_path.read_bytes())},
        "source_archives": {},
    }
    with zipfile.ZipFile(package_path) as master:
        report["package"].update(inspect_zip(master))
        report["package"]["manifest"] = verify_manifest(master)
        report["package"]["checksums"] = verify_sums(master, "SHA256SUMS.txt")
        for label in ("S1", "S2", "S3", "S4"):
            entry = manifest["source_archives"][label]
            require(safe_relative(entry["filename"]).name == entry["filename"],
                    "Source archive filename must be a basename")
            data = master.read(entry["path"])
            current = {"filename": entry["filename"], **check_identity(data, entry, label)}
            (assets / entry["filename"]).write_bytes(data)
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                current.update(inspect_zip(archive))
                if label == "S2":
                    current["checksums"] = verify_sums(archive, "PACKAGE_SHA256SUMS.txt", S2_ROOT + "/")
                    current["output_checksums"] = verify_sums(
                        archive, "output_SHA256SUMS.txt", S2_ROOT + "/", ("PACKAGE_SHA256SUMS.txt",))
                else:
                    current["checksums"] = verify_sums(
                        archive, "output_SHA256SUMS.txt" if label == "S3" else "SHA256SUMS.txt")
                if label == "S4":
                    current["manifest"] = verify_manifest(archive)
                if label == "S1":
                    previous_data = archive.read("Inputs/Kp_Antibiotics_Previous_Supplement.zip")
                    with zipfile.ZipFile(io.BytesIO(previous_data)) as previous:
                        report["embedded_previous_supplement"] = {
                            **identity(previous_data), **inspect_zip(previous),
                            "checksums": verify_sums(previous, "SHA256SUMS.txt")}
                extract_checked(archive, output / label)
            report["source_archives"][label] = current

        index_data = master.read("Tables/publication_source_index.json")
        index = json.loads(index_data)
        require(set(index["archive_files"]) == {"S1", "S2", "S3", "S4"},
                "Source index archive inventory mismatch")
        for label, entry in index["archive_files"].items():
            expected = manifest["source_archives"][label]
            require(entry["file"] == expected["path"], "Source index archive path mismatch")
            check_identity(master.read(entry["file"]), entry, "Source index " + label)
        for path, expected in index["files"].items():
            check_identity(master.read(str(safe_relative(path))), expected, "Source index " + path)
        for key, expected in index["source_members"].items():
            chain = [expected["archive_file"]] + expected["archive_members"]
            check_identity(read_member_chain(master, chain), expected, "Source member " + key)
        for item in index["items"]:
            require(set(item.get("source_member_refs", [])) <= set(index["source_members"]),
                    "Unresolved source-member reference in " + item["id"])
        report["source_index"] = {
            "path": "Tables/publication_source_index.json", **identity(index_data),
            "package_files_checked": len(index["files"]),
            "nested_member_chains_checked": len(index["source_members"]),
            "items": [item["id"] for item in index["items"]],
        }
        exposed_paths = [entry["repository_path"] for entry in manifest["exposed_files"]]
        require(len(exposed_paths) == len(set(exposed_paths)), "Duplicate exposed file path")
        for entry in manifest["exposed_files"]:
            original = read_member_chain(master, entry["source_member_chain"])
            check_identity(original, entry, "Exposed source " + entry["repository_path"])
            exposed = local_path(REPOSITORY, entry["repository_path"]).read_bytes()
            check_identity(exposed, entry, "Exposed file " + entry["repository_path"])
            require(exposed == original, "Exposed copy differs from source bytes")
        report["exposed_files"] = {"checked": len(exposed_paths), "all_identical_to_frozen_sources": True}
        (assets / "publication_source_index.json").write_bytes(index_data)
        extract_checked(master, output / "package")

    documents = {
        "LICENSE": "LICENSE",
        "LICENSES/MIT.txt": "MIT.txt",
        "docs/FINAL_DEPOSIT.md": "REVIEWER_GUIDE.md",
        "docs/ARCHIVAL_DOI.md": "ARCHIVAL_DOI.md",
    }
    report["deposit_documentation"] = []
    for source, asset_name in sorted(documents.items()):
        data = (REPOSITORY / source).read_bytes()
        (assets / asset_name).write_bytes(data)
        report["deposit_documentation"].append({"repository_path": source,
                                               "asset": asset_name, **identity(data)})
    report["limits"] = [
        "Checksum and archive verification do not establish scientific or biological validity.",
        "The unchanged package retains historical documents, algorithms and reports with their original stated scopes.",
        "The 218-check ledger concerns the archived 8 November Results text, not the later author-corrected manuscript.",
        "No sequence assembly, Kleborate/AMRFinderPlus reannotation, phenotype testing or phylogenetic reconstruction is performed.",
        "Release publication and anonymous download verification require separate successful operations.",
    ]
    write_json(assets / "BUILD_VERIFICATION.json", report)
    checksum_lines = [digest(path.read_bytes()) + "  " + path.name
                      for path in sorted(assets.iterdir()) if path.is_file()]
    (assets / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = build(args.output_dir.resolve())
    print(json.dumps({"status": report["status"], "package": report["package"]["filename"],
                      "parts_checked": report["parts"]["count"],
                      "source_index_files_checked": report["source_index"]["package_files_checked"],
                      "source_index_member_chains_checked": report["source_index"]["nested_member_chains_checked"]},
                     sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        print("Deposit verification failed: " + str(error), file=sys.stderr)
        sys.exit(1)
