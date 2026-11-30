#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Publish the verified S1–S4 deposit, with downloaded-byte verification.

Only the fixed repository and release tag below are supported. Existing tags and
assets are never replaced. The GitHub token is read from the environment and is
never written to a report. All mutations are restricted to the new final release.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


REPOSITORY = "aaalshehre2024/klebsiella-amr-genomics"
TAG = "kp-final-deposit-2026-11-30-v1.0.0"
TITLE = "K. pneumoniae final evidence deposit v1.0.0 (S1–S4)"
API_ROOT = "https://api.github.com"
API_VERSION = "2022-11-28"
RECEIPT = "DRAFT_DOWNLOAD_VERIFICATION.json"
RECEIPT_HASH = RECEIPT + ".sha256"
CHECKSUMS = "SHA256SUMS.txt"
REQUIRED = {
    "Kp_Submission_Supplementary_Package_2026-11-29.zip",
    "Kp_Updated_Results_Evidence_2026-11-08.zip",
    "Kp_Reviewer_Support_2026-11-14.zip",
    "Kp_Revision_QC_iucD_Audit_2026-11-15.zip",
    "Kp_Final_Verification_and_Source_Composition_2026-11-29.zip",
    "publication_source_index.json",
    "BUILD_VERIFICATION.json",
    "REPRODUCTION_VERIFICATION.json",
}


class DepositError(RuntimeError):
    """A checked publication or identity condition failed."""


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Do not forward the GitHub credential to a download-storage origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlparse(newurl)
        if parsed.scheme != "https":
            raise DepositError("Refused a non-HTTPS download redirect")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            previous = urllib.parse.urlparse(req.full_url)
            if (previous.scheme, previous.netloc) != (parsed.scheme, parsed.netloc):
                redirected.remove_header("Authorization")
        return redirected


def encode_json(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def identity(path):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    return {"name": path.name, "bytes": size, "sha256": digest.hexdigest()}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode_json(value))


class GitHub:
    def __init__(self, repo, token):
        self.repo = repo
        self.token = token
        self.base = f"{API_ROOT}/repos/{repo}"
        self.opener = urllib.request.build_opener(SafeRedirect())

    def request(self, method, url, *, value=None, data=None, content_type=None, auth=True, accept=None):
        if not url:
            url = self.base
        elif url.startswith("/"):
            url = self.base + url
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https":
            raise DepositError("HTTPS is required")
        if auth and parsed.netloc not in {"api.github.com", "uploads.github.com"}:
            raise DepositError("Refused to send authentication outside the GitHub API")
        if method != "GET" and parsed.netloc not in {"api.github.com", "uploads.github.com"}:
            raise DepositError("Refused a write outside the GitHub API")
        headers = {
            "Accept": accept or "application/vnd.github+json",
            "User-Agent": "klebsiella-final-deposit-verifier/1.0.0",
        }
        if parsed.netloc in {"api.github.com", "uploads.github.com"}:
            headers["X-GitHub-Api-Version"] = API_VERSION
        if auth:
            headers["Authorization"] = "Bearer " + self.token
        if value is not None:
            data = encode_json(value)
            content_type = "application/json"
        if data is not None:
            headers["Content-Type"] = content_type or "application/octet-stream"
            headers["Content-Length"] = str(len(data))
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        # Only reads are retried. An interrupted write is inspected on the next
        # invocation instead of being blindly repeated.
        attempts = 4 if method == "GET" else 1
        for attempt in range(attempts):
            try:
                return self.opener.open(request, timeout=60)
            except urllib.error.HTTPError as error:
                if method == "GET" and error.code in {429, 500, 502, 503, 504} and attempt + 1 < attempts:
                    error.close()
                    time.sleep(2 ** attempt)
                    continue
                raise
            except urllib.error.URLError:
                if method != "GET" or attempt + 1 == attempts:
                    raise DepositError("Network request failed; any partial draft is preserved") from None
                time.sleep(2 ** attempt)

    def json(self, method, path, *, value=None, missing_ok=False, auth=True):
        try:
            with self.request(method, path, value=value, auth=auth) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
            if missing_ok and status == 404:
                return None
            raise DepositError(f"GitHub {method} failed with HTTP {status}; remote state was not reset") from None

    def release(self):
        # Authenticated listings include drafts; get-by-tag is not used to infer
        # that a draft does not exist.
        for page in range(1, 21):
            entries = self.json("GET", f"/releases?per_page=100&page={page}")
            matches = [entry for entry in entries if entry["tag_name"] == TAG]
            if len(matches) > 1:
                raise DepositError("Multiple releases share the intended tag")
            if matches:
                return matches[0]
            if len(entries) < 100:
                return None
        raise DepositError("Release inventory exceeds the supported pagination limit")

    def assets(self, release_id):
        items = []
        for page in range(1, 21):
            part = self.json("GET", f"/releases/{release_id}/assets?per_page=100&page={page}")
            items.extend(part)
            if len(part) < 100:
                break
        else:
            raise DepositError("Asset inventory exceeds the supported pagination limit")
        if len({item["name"] for item in items}) != len(items):
            raise DepositError("The release contains duplicate asset names")
        return {item["name"]: item for item in items}

    def tag_commit(self):
        ref = self.json("GET", "/git/ref/tags/" + urllib.parse.quote(TAG, safe=""), missing_ok=True)
        if ref is None:
            return None
        obj = ref["object"]
        for _ in range(10):
            if obj["type"] == "commit":
                return obj["sha"]
            if obj["type"] != "tag":
                raise DepositError("The release tag does not resolve to a commit")
            obj = self.json("GET", "/git/tags/" + obj["sha"])["object"]
        raise DepositError("The release tag has excessive tag indirection")

    def download_identity(self, url, *, auth):
        try:
            with self.request("GET", url, auth=auth, accept="application/octet-stream") as response:
                digest = hashlib.sha256()
                size = 0
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    size += len(chunk)
                    digest.update(chunk)
            return {"bytes": size, "sha256": digest.hexdigest()}
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
            raise DepositError(f"Asset download failed with HTTP {status}") from None

    def upload(self, release, path):
        upload_url = release["upload_url"].split("{", 1)[0]
        expected_path = f"/repos/{self.repo}/releases/{release['id']}/assets"
        parsed = urllib.parse.urlparse(upload_url)
        if parsed.scheme != "https" or parsed.netloc != "uploads.github.com" or parsed.path != expected_path:
            raise DepositError("Unexpected release upload endpoint")
        url = upload_url + "?" + urllib.parse.urlencode({"name": path.name})
        try:
            with self.request("POST", url, data=path.read_bytes(),
                              content_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream") as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
            raise DepositError(f"Upload of {path.name} failed with HTTP {status}; existing assets were preserved") from None


def prepare_assets(directory):
    if not directory.is_dir():
        raise DepositError("The verified assets directory is missing")
    for path in directory.iterdir():
        if not path.is_file() or path.is_symlink() or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", path.name):
            raise DepositError("Release assets must be regular files with simple, unique filenames")
    absent = REQUIRED - {path.name for path in directory.iterdir()}
    if absent:
        raise DepositError("Missing required release assets: " + ", ".join(sorted(absent)))
    for name in ("BUILD_VERIFICATION.json", "REPRODUCTION_VERIFICATION.json"):
        report = json.loads((directory / name).read_text(encoding="utf-8"))
        if report.get("status") != "PASS":
            raise DepositError(name + " does not record status PASS")
    paths = sorted(path for path in directory.iterdir() if path.name not in {CHECKSUMS, RECEIPT, RECEIPT_HASH})
    checksums = "".join(f"{identity(path)['sha256']}  {path.name}\n" for path in paths)
    (directory / CHECKSUMS).write_text(checksums, encoding="utf-8", newline="\n")
    paths.append(directory / CHECKSUMS)
    return {path.name: identity(path) for path in sorted(paths)}


def verify_remote_asset(github, asset, expected, *, anonymous=False):
    if asset.get("state") != "uploaded" or asset.get("size") != expected["bytes"]:
        raise DepositError("Remote asset state or size mismatch: " + expected["name"])
    remote_digest = asset.get("digest")
    if remote_digest and remote_digest != "sha256:" + expected["sha256"]:
        raise DepositError("Remote asset digest mismatch: " + expected["name"])
    url = asset["browser_download_url"] if anonymous else asset["url"]
    observed = github.download_identity(url, auth=not anonymous)
    if observed != {key: expected[key] for key in ("bytes", "sha256")}:
        raise DepositError("Downloaded bytes differ: " + expected["name"])
    return {**expected, "asset_id": asset["id"]}


def release_notes(repo, commit, payload):
    base = f"https://github.com/{repo}"
    rows = "\n".join(f"| `{item['name']}` | {item['bytes']:,} | `{item['sha256']}` |" for item in payload.values())
    return f"""## Final frozen evidence deposit: Supplementary Data S1–S4

This release preserves the complete 29 November 2026 supplementary evidence
package, its source index, corrected Figure 1 sources, source-composition
materials, and verification records. The full package and its four source ZIPs
retain their original bytes.

**Repository commit:** [`{commit}`]({base}/commit/{commit})  
**Reviewer entry point:** [README at this release]({base}/blob/{TAG}/README.md)  
**Reconstruction instructions:** [Final deposit guide]({base}/blob/{TAG}/docs/FINAL_DEPOSIT.md)

| Supplementary data | Download asset |
|---|---|
| S1 — original frozen analysis | `Kp_Updated_Results_Evidence_2026-11-08.zip` |
| S2 — reviewer-support audit | `Kp_Reviewer_Support_2026-11-14.zip` |
| S3 — QC and iucD revision audit | `Kp_Revision_QC_iucD_Audit_2026-11-15.zip` |
| S4 — final correction, Figure 1 and verification | `Kp_Final_Verification_and_Source_Composition_2026-11-29.zip` |

The 29 November Word/PDF documents inside the frozen package are dated
supplementary snapshots. They are not represented as the later author-corrected
submission manuscript. The historical repository commit
`d618942a6e0e218621cd1cf6741e11fbab1367fa` and older candidate remain historical.

### Verification and scope

`BUILD_VERIFICATION.json` records archive, manifest and source-index identity
checks. `REPRODUCTION_VERIFICATION.json` records the numerical reconstruction
that was actually rerun. `DRAFT_DOWNLOAD_VERIFICATION.json` records fresh
authenticated downloads of every payload asset before publication; its separate
`.sha256` file verifies that receipt without creating a circular checksum chain.
After publication the workflow independently downloads all assets without
authentication. That result and any failure are retained in the
[publication workflow]({base}/actions/workflows/final-deposit.yml).

Checksum identity and numerical reconstruction have separate scopes. They do
not establish sequence reannotation, phenotypic validation, or validation of
every sentence in a later manuscript. The 218 archived text checks apply to the
8 November Results text. The S4 source-composition correction reclassifies 29
location values and changes eight cells; preserved S1–S3 remain unchanged.

### Permissions and citation

New deposit tools and reviewer documentation have the scoped MIT permission
listed in [LICENSE]({base}/blob/{TAG}/LICENSE). Preserved archives, historical
code and third-party materials retain their supplied terms; no blanket license
is asserted for the mixed package. Cite this exact tag/commit until a verified
version-specific archival DOI is available. No DOI has been assigned by this
release workflow.

### Payload identities

`SHA256SUMS.txt` covers the payload files below except itself. The download
verification receipt and its sidecar are added only after payload verification.

| File | Bytes | SHA-256 |
|---|---:|---|
{rows}
"""


def publish(args):
    if args.repo != REPOSITORY or not re.fullmatch(r"[0-9a-f]{40}", args.commit):
        raise DepositError("The fixed repository and a full lowercase commit SHA are required")
    payload = prepare_assets(args.assets)
    if args.validate_only:
        print(json.dumps({"status": "PASS", "local_assets": len(payload), "remote_operations": False}))
        return
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise DepositError("A GitHub token is required in GH_TOKEN or GITHUB_TOKEN")
    github = GitHub(args.repo, token)
    metadata = github.json("GET", "")
    if metadata.get("private") or metadata.get("full_name", "").lower() != args.repo.lower():
        raise DepositError("The intended public repository could not be confirmed")
    github.json("GET", "/git/commits/" + args.commit)
    target = github.tag_commit()
    if target is not None and target != args.commit:
        raise DepositError("The existing release tag points to a different commit; no ref was moved")
    release = github.release()
    if release is not None and release.get("target_commitish") != args.commit:
        raise DepositError("The existing release targets a different revision; no release was changed")
    if target is None:
        if release is not None:
            raise DepositError("Existing release has no resolvable tag; inspect it before resuming")
        github.json("POST", "/git/refs", value={"ref": "refs/tags/" + TAG, "sha": args.commit})
    notes = release_notes(args.repo, args.commit, payload)
    if release is None:
        release = github.json("POST", "/releases", value={
            "tag_name": TAG, "target_commitish": args.commit, "name": TITLE,
            "body": notes, "draft": True, "prerelease": False,
            "generate_release_notes": False,
        })
    published = not release["draft"]
    if published and release.get("prerelease"):
        raise DepositError("An existing published prerelease is not the intended final release")
    remote = github.assets(release["id"])
    permitted = set(payload) | {RECEIPT, RECEIPT_HASH}
    unexpected = set(remote) - permitted
    if unexpected:
        raise DepositError("Unexpected existing release assets were preserved: " + ", ".join(sorted(unexpected)))
    verified = []
    for name, expected in payload.items():
        if name not in remote:
            if published:
                raise DepositError("Published release is missing expected asset: " + name)
            remote[name] = github.upload(release, args.assets / name)
        verified.append(verify_remote_asset(github, remote[name], expected))
        print("Verified uploaded payload: " + name, flush=True)
    receipt = {
        "status": "PASS", "repository": args.repo, "tag": TAG, "source_commit": args.commit,
        "download_mode": "authenticated GitHub asset API; fresh streamed bytes",
        "scope": "Payload byte identity only; scientific reconstruction is recorded separately.",
        "receipt_scope": "All payload assets, including SHA256SUMS.txt; this receipt and its sidecar are verified separately.",
        "assets_verified": verified,
    }
    write_json(args.assets / RECEIPT, receipt)
    receipt_identity = identity(args.assets / RECEIPT)
    (args.assets / RECEIPT_HASH).write_text(receipt_identity["sha256"] + "  " + RECEIPT + "\n", encoding="utf-8")
    all_assets = dict(payload)
    for name in (RECEIPT, RECEIPT_HASH):
        expected = identity(args.assets / name)
        all_assets[name] = expected
        if name not in remote:
            if published:
                raise DepositError("Published release is missing its download-verification receipt")
            remote[name] = github.upload(release, args.assets / name)
        verify_remote_asset(github, remote[name], expected)
    write_json(args.report_dir / RECEIPT, receipt)
    if github.tag_commit() != args.commit:
        raise DepositError("The release tag changed during verification; publication stopped")
    if not published:
        release = github.json("PATCH", f"/releases/{release['id']}", value={
            "name": TITLE, "body": notes, "draft": False, "prerelease": False, "make_latest": "true",
        })
        if release.get("draft") or release.get("prerelease"):
            raise DepositError("GitHub did not report a public final release")
    print("Release published; verifying anonymous downloads", flush=True)
    # A brief retry handles publication propagation without changing any asset.
    public = None
    for attempt in range(5):
        public = github.json("GET", "/releases/tags/" + TAG, auth=False, missing_ok=True)
        if public is not None:
            break
        time.sleep(2 ** attempt)
    if public is None or public.get("draft") or public.get("id") != release["id"]:
        raise DepositError("Public release metadata could not be verified without authentication")
    public_assets = {item["name"]: item for item in public["assets"]}
    if set(public_assets) != set(all_assets):
        raise DepositError("Anonymous release asset inventory differs from the verified inventory")
    anonymous = []
    for name, expected in all_assets.items():
        anonymous.append(verify_remote_asset(github, public_assets[name], expected, anonymous=True))
        print("Verified anonymous download: " + name, flush=True)
    result = {
        "status": "PASS", "repository": args.repo, "tag": TAG, "source_commit": args.commit,
        "release_id": public["id"], "release_url": public["html_url"],
        "draft": public["draft"], "prerelease": public["prerelease"],
        "immutable": public.get("immutable"), "published_at": public.get("published_at"),
        "authorization_sent_for_public_checks": False,
        "scope": "Fresh anonymous metadata and asset downloads; exact asset sizes and SHA-256 match local verified bytes.",
        "assets_verified": anonymous,
    }
    write_json(args.report_dir / "PUBLIC_DOWNLOAD_VERIFICATION.json", result)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(f"## Final evidence deposit published\n\n[{TAG}]({public['html_url']})\n\n")
            handle.write(f"Commit: `{args.commit}`. All {len(anonymous)} assets were freshly downloaded without authentication and matched their SHA-256 values.\n\n")
            handle.write("The workflow artifact contains the public-download verification receipt. Archive identity and scientific reconstruction have separate documented scopes.\n")
    print(json.dumps({"status": "PASS", "release_url": public["html_url"], "anonymous_assets_verified": len(anonymous)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--report-dir", type=Path, default=Path("local_outputs/publication"))
    parser.add_argument("--validate-only", action="store_true", help="Validate local assets without any network or publication")
    args = parser.parse_args()
    try:
        publish(args)
    except (DepositError, OSError, ValueError, KeyError) as error:
        message = str(error)
        # Defensive redaction; credentials are never intentionally interpolated.
        for name in ("GH_TOKEN", "GITHUB_TOKEN"):
            if os.environ.get(name):
                message = message.replace(os.environ[name], "[REDACTED]")
        write_json(args.report_dir / "PUBLICATION_FAILURE.json", {
            "status": "FAIL", "repository": args.repo, "tag": TAG,
            "source_commit": args.commit, "message": message,
            "remote_state": "Any created tag, draft or published release was preserved for inspection; no destructive rollback was attempted.",
        })
        print("Publication stopped: " + message, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
