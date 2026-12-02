#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Add verified S5/S6 assets to one existing release without moving its tag."""

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile


REPOSITORY = "aaalshehre2024/klebsiella-amr-genomics"
TAG = "kp-final-deposit-2026-11-30-v1.0.0"
RECEIPT = "SUPPLEMENTARY_ADDENDA_VERIFICATION_2026-12-02.json"
ROOT = Path(__file__).resolve().parents[2]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def repo_path(value):
    path = (ROOT / value).resolve()
    require(path.is_relative_to(ROOT), "Manifest path escapes repository")
    require(path.is_file(), f"Missing input: {value}")
    return path


def identity(path, item):
    require(path.stat().st_size == item["size_bytes"], f"Size mismatch: {path.name}")
    require(sha256(path) == item["sha256"], f"SHA-256 mismatch: {path.name}")


def check_zip(path):
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        require(len(names) == len(set(names)), f"Duplicate ZIP paths: {path.name}")
        for entry in entries:
            name = entry.filename
            pure = PurePosixPath(name)
            require(not pure.is_absolute() and ".." not in pure.parts and "\\" not in name,
                    f"Unsafe ZIP path in {path.name}")
            require(not (pure.parts and ":" in pure.parts[0]), "Drive-prefixed ZIP path")
            require(not stat.S_ISLNK(entry.external_attr >> 16), "ZIP symlink is not permitted")
            require(not entry.flag_bits & 1, "Encrypted ZIP entry is not permitted")
        require(archive.testzip() is None, f"ZIP CRC failure: {path.name}")
        return len(entries)


def reconstruct(manifest, output):
    archive_dir = output / "assets"
    archive_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for item in manifest["archives"]:
        name = item["filename"]
        require(Path(name).name == name and name.endswith(".zip"), "Invalid archive filename")
        require(bool(item.get("path")) != bool(item.get("parts")), "Provide path or parts, exclusively")
        target = archive_dir / name
        if item.get("path"):
            source = repo_path(item["path"])
            identity(source, item)
            if source != target.resolve():
                shutil.copyfile(source, target)
        else:
            with target.open("wb") as combined:
                for part in item["parts"]:
                    source = repo_path(part["path"])
                    identity(source, part)
                    with source.open("rb") as stream:
                        shutil.copyfileobj(stream, combined)
        identity(target, item)
        entries = check_zip(target)
        checksum = archive_dir / (name + ".sha256")
        checksum.write_text(f"{item['sha256']}  {name}\n", encoding="utf-8")
        records.append({"label": item["label"], "filename": name,
                        "size_bytes": item["size_bytes"], "sha256": item["sha256"],
                        "zip_entries": entries, "zip_crc": "passed"})
    return archive_dir, records


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GitHub:
    def __init__(self):
        self.token = os.environ.get("GH_TOKEN")
        require(bool(self.token), "GH_TOKEN is required for publication")
        self.opener = urllib.request.build_opener(NoRedirect())

    def call(self, endpoint, method="GET", payload=None, content_type="application/json"):
        url = endpoint if endpoint.startswith("https://") else "https://api.github.com" + endpoint
        require(urllib.parse.urlsplit(url).hostname in {"api.github.com", "uploads.github.com"},
                "Unexpected authenticated API host")
        data = payload if isinstance(payload, bytes) else (
            json.dumps(payload).encode("utf-8") if payload is not None else None)
        request = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": "Bearer " + self.token,
            "Accept": "application/vnd.github+json",
            "Content-Type": content_type,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "klebsiella-supplementary-addenda"})
        try:
            with self.opener.open(request, timeout=120) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            raise RuntimeError(f"GitHub {method} failed with HTTP {error.code}") from None

    def state(self, original, release_name):
        prefix = f"/repos/{REPOSITORY}"
        release = self.call(prefix + "/releases/tags/" + urllib.parse.quote(TAG, safe=""))
        require(release["id"] == original["id"] and release["tag_name"] == TAG,
                "Release identity changed")
        require(not release["draft"] and not release.get("immutable", False),
                "Release must be published and mutable")
        require(release["name"] in (original["name"], release_name), "Release name changed unexpectedly")
        tag = self.call(prefix + "/git/ref/tags/" + urllib.parse.quote(TAG, safe=""))
        require(tag["object"]["type"] == "commit" and
                tag["object"]["sha"] == original["original_tag_commit"], "Original tag changed")
        assets = []
        page = 1
        while True:
            batch = self.call(prefix + f"/releases/{original['id']}/assets?per_page=100&page={page}")
            assets.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        require(len({item["name"] for item in assets}) == len(assets), "Duplicate asset names")
        by_name = {item["name"]: item for item in assets}
        for previous in original["assets"]:
            current = by_name.get(previous["name"])
            require(current is not None, f"Original asset missing: {previous['name']}")
            for key in ("id", "name", "size", "digest"):
                require(current.get(key) == previous.get(key),
                        f"Original asset changed: {previous['name']} ({key})")
        return release, by_name

    def ensure_asset(self, release_id, path, assets):
        expected = sha256(path)
        existing = assets.get(path.name)
        if existing:
            require(existing["size"] == path.stat().st_size, f"Existing asset size conflict: {path.name}")
            require(existing.get("digest") == "sha256:" + expected,
                    f"Existing asset digest conflict: {path.name}; refusing replacement")
            return existing
        endpoint = (f"https://uploads.github.com/repos/{REPOSITORY}/releases/{release_id}/assets?" +
                    urllib.parse.urlencode({"name": path.name}))
        asset = self.call(endpoint, "POST", path.read_bytes(),
                          "application/zip" if path.suffix == ".zip" else "application/octet-stream")
        require(asset["size"] == path.stat().st_size and asset.get("digest") == "sha256:" + expected,
                f"Uploaded asset identity mismatch: {path.name}")
        assets[path.name] = asset
        return asset


def download_public(url, destination):
    require(url.startswith(f"https://github.com/{REPOSITORY}/releases/download/{TAG}/"),
            "Unexpected public download URL")
    # This separate request carries no Authorization header, cookie, or API token.
    request = urllib.request.Request(url, headers={"User-Agent": "klebsiella-public-download-check"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as stream:
                require(response.status == 200, "Public download did not return HTTP 200")
                shutil.copyfileobj(response, stream)
            return
        except urllib.error.HTTPError as error:
            if error.code not in (404, 429, 502, 503) or attempt == 4:
                raise RuntimeError(f"Anonymous download failed with HTTP {error.code}") from None
            time.sleep(2 ** attempt)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(manifest["schema_version"] == 1 and manifest["repository"] == REPOSITORY and
            manifest["release_tag"] == TAG, "Manifest destination mismatch")
    require([item["label"] for item in manifest["archives"]] == ["S5", "S6"], "Expected S5 and S6")
    require(len({item["filename"] for item in manifest["archives"]}) == 2, "Duplicate archive filename")
    original = json.loads(repo_path(manifest["original_release"]).read_text(encoding="utf-8"))
    require(original["id"] == 463881634 and original["tag_name"] == TAG, "Unexpected original release")
    release_name = manifest.get("release_name", original["name"])
    notes = repo_path(manifest["addendum_notes"]).read_text(encoding="utf-8")
    expected_body = original["body"] + "\n---\n\n" + notes.strip() + "\n"
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    archive_dir, records = reconstruct(manifest, output)
    report = {"schema_version": 1, "repository": REPOSITORY, "release_tag": TAG,
              "release_id": original["id"], "original_tag_commit": original["original_tag_commit"],
              "source_commit": os.environ.get("GITHUB_SHA"), "manifest_sha256": sha256(manifest_path),
              "checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "archives": records, "scope": "Archive identity, ZIP integrity and public delivery; no scientific reanalysis."}
    write_json(output / "LOCAL_INPUT_VERIFICATION.json", report)
    if args.verify_only:
        print("Verified exact S5/S6 archive bytes, source parts and ZIP integrity.")
        return
    client = GitHub()
    release, assets = client.state(original, release_name)
    require(release["body"] in (original["body"], expected_body),
            "Release notes changed concurrently; refusing to overwrite")
    require(not {item["filename"] for item in records} & {item["name"] for item in original["assets"]},
            "Addendum filename overlaps original release")
    downloads = output / "anonymous_downloads"
    downloads.mkdir(exist_ok=True)
    for item in records:
        for name in (item["filename"], item["filename"] + ".sha256"):
            source = archive_dir / name
            asset = client.ensure_asset(original["id"], source, assets)
            target = downloads / name
            download_public(asset["browser_download_url"], target)
            require(target.stat().st_size == source.stat().st_size and sha256(target) == sha256(source),
                    f"Public download mismatch: {name}")
            if name.endswith(".zip"):
                require(check_zip(target) == item["zip_entries"], "Public ZIP entry count mismatch")
                item.update({"asset_id": asset["id"], "download_url": asset["browser_download_url"],
                             "anonymous_download_sha256": sha256(target), "anonymous_download": "passed"})
    # Check the live body and original asset identities again immediately before editing notes.
    release, assets = client.state(original, release_name)
    require(release["body"] in (original["body"], expected_body), "Concurrent release note edit")
    if release["body"] != expected_body or release["name"] != release_name:
        client.call(f"/repos/{REPOSITORY}/releases/{original['id']}", "PATCH",
                    {"body": expected_body, "name": release_name})
    release, assets = client.state(original, release_name)
    require(release["body"] == expected_body and release["name"] == release_name,
            "Release addendum was not saved exactly")
    report.update({"original_assets_unchanged": True, "original_assets_checked": len(original["assets"]),
                   "original_tag_unchanged": True, "original_body_sha256": hashlib.sha256(original["body"].encode()).hexdigest(),
                   "updated_body_sha256": hashlib.sha256(expected_body.encode()).hexdigest(),
                   "release_url": release["html_url"], "release_name": release_name, "status": "passed"})
    receipt_path = output / RECEIPT
    previous_receipt = assets.get(RECEIPT)
    if previous_receipt:
        download_public(previous_receipt["browser_download_url"], receipt_path)
        previous = json.loads(receipt_path.read_text(encoding="utf-8"))
        for key in ("repository", "release_tag", "release_id", "original_tag_commit", "manifest_sha256",
                    "original_body_sha256", "updated_body_sha256", "original_assets_unchanged", "release_name", "status"):
            require(previous.get(key) == report[key], f"Existing receipt conflicts: {key}")
        require(previous.get("archives") == records, "Existing receipt archive identities conflict")
        report["existing_release_receipt_preserved"] = True
    else:
        write_json(receipt_path, report)
        asset = client.ensure_asset(original["id"], receipt_path, assets)
        receipt_download = downloads / RECEIPT
        download_public(asset["browser_download_url"], receipt_download)
        require(sha256(receipt_download) == sha256(receipt_path), "Receipt public download mismatch")
    receipt_checksum = output / (RECEIPT + ".sha256")
    receipt_checksum.write_text(f"{sha256(receipt_path)}  {RECEIPT}\n", encoding="utf-8")
    checksum_asset = client.ensure_asset(original["id"], receipt_checksum, assets)
    checksum_download = downloads / receipt_checksum.name
    download_public(checksum_asset["browser_download_url"], checksum_download)
    require(sha256(checksum_download) == sha256(receipt_checksum),
            "Receipt checksum public download mismatch")
    release, _ = client.state(original, release_name)
    require(release["body"] == expected_body and release["name"] == release_name,
            "Final release note mismatch")
    write_json(output / "PUBLICATION_RUN_VERIFICATION.json", report)
    print("Published S5/S6 assets; anonymous downloads match; original tag and all original assets unchanged.")


if __name__ == "__main__":
    main()
