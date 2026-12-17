#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Publish the exact S7 archive without replacing release assets or moving the tag."""

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1] / "scripts" / "release_addenda"))
from publish_addenda import (GitHub, REPOSITORY, TAG, check_zip, download_public,
                            identity, require, sha256, write_json)

FILENAME = "KP_Profile_Reproducibility_Package_2026-12-17.zip"
EXPECTED = {"size_bytes": 545790,
            "sha256": "e3985ffc7a1d93d43c85bca3f9431ece304773d2f7591e7e5ef391929fe3301b"}
TAG_COMMIT = "002aca8c69e5941c1f9cb0835ce132041ab9dcbf"
RELEASE_NAME = "K. pneumoniae evidence deposit v1.0.0 (S1–S7 Supplementary)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    archive = BASE / FILENAME
    identity(archive, EXPECTED)
    require(check_zip(archive) == 9, "Expected exactly nine S7 ZIP members")
    snapshot = BASE / "ORIGINAL_RELEASE_EXACT.json"
    original = json.loads(snapshot.read_text(encoding="utf-8"))
    require(original["id"] == 463881634 and original["tag_name"] == TAG,
            "Unexpected original release")
    require(original["original_tag_commit"] == TAG_COMMIT, "Unexpected original tag commit")
    original_names = {item["name"] for item in original["assets"]}
    require(len(original["assets"]) == len(original_names) == 21, "Expected 21 original assets")
    added_names = {FILENAME, FILENAME + ".sha256"}
    require(not original_names & added_names, "S7 names overlap original assets")
    notes_path = BASE / "ADDENDUM.md"
    notes = notes_path.read_text(encoding="utf-8").strip()
    require(bool(notes), "Empty S7 release addendum")
    expected_body = original["body"] + "\n---\n\n" + notes + "\n"
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    checksum = output / (FILENAME + ".sha256")
    checksum.write_text(f"{EXPECTED['sha256']}  {FILENAME}\n", encoding="utf-8")
    report = {"schema_version": 1, "repository": REPOSITORY, "release_tag": TAG,
              "release_id": original["id"], "original_tag_commit": TAG_COMMIT,
              "source_commit": os.environ.get("GITHUB_SHA"),
              "checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "snapshot_sha256": sha256(snapshot), "addendum_sha256": sha256(notes_path),
              "archive": {"label": "S7", "filename": FILENAME, **EXPECTED,
                          "zip_entries": 9, "zip_crc": "passed"},
              "scope": "Exact archive identity, ZIP integrity and public delivery; no scientific reanalysis."}
    write_json(output / "LOCAL_INPUT_VERIFICATION.json", report)
    if args.verify_only:
        print("Verified S7 archive size, SHA-256 and ZIP integrity; no network requests made.")
        return

    client = GitHub()

    def checked_state():
        release, assets = client.state(original, RELEASE_NAME)
        require(release["body"] in (original["body"], expected_body),
                "Release notes changed unexpectedly; refusing to overwrite")
        require(set(assets) <= original_names | added_names,
                "Unexpected concurrent release asset addition")
        require(release["prerelease"] == original["prerelease"] and
                release["target_commitish"] == original["target_commitish"],
                "Release metadata changed unexpectedly")
        return release, assets

    downloads = output / "anonymous_downloads"
    downloads.mkdir(exist_ok=True)
    deliveries = []
    for source in (archive, checksum):
        _, assets = checked_state()
        asset = client.ensure_asset(original["id"], source, assets)
        target = downloads / source.name
        download_public(asset["browser_download_url"], target)
        require(target.read_bytes() == source.read_bytes(), f"Public download differs: {source.name}")
        if source == archive:
            require(check_zip(target) == 9, "Public ZIP member count mismatch")
        deliveries.append({"filename": source.name, "asset_id": asset["id"],
                           "download_url": asset["browser_download_url"],
                           "size_bytes": target.stat().st_size, "sha256": sha256(target),
                           "anonymous_download": "byte-identical"})

    release, _ = checked_state()
    if release["body"] != expected_body or release["name"] != RELEASE_NAME:
        client.call(f"/repos/{REPOSITORY}/releases/{original['id']}", "PATCH",
                    {"body": expected_body, "name": RELEASE_NAME})
    release, assets = checked_state()
    require(release["body"] == expected_body and release["name"] == RELEASE_NAME,
            "Release title or append-only notes were not saved exactly")
    require(set(assets) == original_names | added_names, "Final release asset set differs")
    for delivered in deliveries:
        live = assets[delivered["filename"]]
        require(live["id"] == delivered["asset_id"] and live["size"] == delivered["size_bytes"] and
                live.get("digest") == "sha256:" + delivered["sha256"], "Published S7 asset changed")
    report.update({"status": "passed", "release_name": RELEASE_NAME,
                   "release_url": release["html_url"], "deliveries": deliveries,
                   "original_assets_checked": 21, "original_assets_unchanged": True,
                   "original_tag_unchanged": True, "original_body_preserved": True,
                   "original_body_sha256": hashlib.sha256(original["body"].encode("utf-8")).hexdigest(),
                   "updated_body_sha256": hashlib.sha256(expected_body.encode("utf-8")).hexdigest()})
    write_json(output / "PUBLICATION_VERIFICATION.json", report)
    print("S7 ZIP and checksum verified publicly; original release assets and tag unchanged.")


if __name__ == "__main__":
    main()
