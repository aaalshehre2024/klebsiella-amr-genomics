# Supplementary Data S7 — profile-stratified co-detection audit

This directory preserves the exact reviewed archive for the 17 December 2026 profile-stratified analysis supporting main-text Table 4.

- [Repository archive](KP_Profile_Reproducibility_Package_2026-12-17.zip)
- [Release download](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/download/kp-final-deposit-2026-11-30-v1.0.0/KP_Profile_Reproducibility_Package_2026-12-17.zip)
- [Release page](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0)
- [Publication notes](ADDENDUM.md)

**Size:** 545,790 bytes. **SHA-256:** `e3985ffc7a1d93d43c85bca3f9431ece304773d2f7591e7e5ef391929fe3301b`.

The ZIP contains the record audit, stratified results, input manifest, reconstruction script, verification reports and internal SHA256SUMS.txt. Its nine members retain their original names and bytes.

The separately dated S7 addition does not change the original release tag or replace S1–S6. The tagged automatic source ZIP retains its original scope. Use the named S7 asset or this directory for the new profile analysis.

## Verify publication inputs

From the repository root:

```bash
python3 release_addenda/2026-12-17_S7/publish_s7.py --verify-only --output-dir local_outputs/s7-verification
```

The publication workflow verifies the local archive before uploading it, checks public download identity, and retains PUBLICATION_VERIFICATION.json as a workflow artifact. The publisher refuses replacement of an existing asset with different bytes and refuses unexpected changes to the original release assets or tag.
