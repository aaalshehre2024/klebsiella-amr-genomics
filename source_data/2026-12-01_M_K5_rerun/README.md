# M_K5 rerun addendum — 1 December 2026

This dated addendum deposits the complete new M_K5 Kleborate output package supplied after the frozen S1–S4 release. Its source label is `M_K5_5413_PDG000000012.2539`. It is associated with the historical P06/P28 package group, whose original retained archive was truncated.

## Download and inspect

- [Complete original rerun ZIP](M_K5_5413_PDG000000012_2539_rerun_2026-12-01.zip): all 67 supplied files, including outputs concatenated across the ten rerun batches, individual batch outputs, commands, logs, native verification records and input/reference fingerprints.
- [Main Kleborate output](native/klebsiella_pneumo_complex_output.txt): unchanged 117-column native results for browsing.
- [Input manifest](native/input_manifest.tsv) and [assembly status](native/assembly_status.tsv).
- [Dated Table S2 addendum row](Table_S02_M_K5_rerun_addendum.csv).
- [Independent verification report](VERIFICATION.json), [source manifest](INPUT_MANIFEST.json) and [file checksums](SHA256SUMS.txt).

The ZIP was uploaded as `M_K5_5413_PDG000000012_2539_FINAL_kleborate_results(2).zip`. Only its repository filename was made explicit about the rerun date; its bytes are unchanged. The full detailed-AMR table is inside the ZIP at `final_full_results/klebsiella_pneumo_complex_hAMRonization_output.txt`.

## Independently recounted inventory

| Measure | Count |
|---|---:|
| Versioned assembly inputs | 987 |
| Unique input assembly identifiers | 987 |
| Main Kleborate result rows | 987 |
| Main output columns | 117 |
| Leading ST | ST11 (987; 100%) |
| Detailed-AMR annotation rows, raw | 20,138 |
| Exact-distinct complete detailed-AMR rows | 16,316 |
| Excess rows attributable to exact duplicates | 3,822 |
| Detailed-AMR output columns | 32 |
| Assemblies with detailed-AMR output | 987/987 |
| Batches | 10: nine of 100 and one of 87 |

Use **20,138** for a raw detailed-AMR row column consistent with the historical inventory. The **16,316** count removes exact duplicates across all fields within this rerun; it is reported separately. These rows are annotation observations, not additional isolates or inferred gene copies.

All main rows carry `Klebsiella pneumoniae` with a strong species match. Native QC warnings are preserved: 881 rows contain `-`, 105 contain `ambiguous_bases`, and one contains `total_size`. Complete output coverage does not assert that every genome passes every quality criterion.

## Relationship to the frozen evidence

The [historical upload registry](../../audits/2026-11-02_combined/upload_registry.csv) identifies P28 as a byte-identical reupload of P06. The new package's `excluded_prior_result.tsv` identifies that old 196,536-byte unreadable archive by its exact SHA-256 and records its exclusion from the genome-input scan.

| Evidence version | SHA-256 |
|---|---|
| Original P06/P28 truncated archive | `c68001a342839521b44ea312c2220cc186138f616879b36404651c061013641d` |
| New 871,738-byte rerun ZIP | `b82d4b41035a4de1e469735be5564b2a92236d2b5cee4ed296dd5634443758fd` |

The new native outputs are a separate rerun, not a recovered copy of the historical results. Equality with the historical input set and missing output cannot be established from the old archive. The `5413` in the directory label is not used as a denominator: the supplied input manifest establishes 987 discovered versioned assemblies.

The [frozen S1–S4 release](https://github.com/aaalshehre2024/klebsiella-amr-genomics/releases/tag/kp-final-deposit-2026-11-30-v1.0.0), its Table S2 and its study-wide results are preserved. The original 34 submission identifiers and 28 distinct payloads remain historical inventory counts. This newly supplied package is documented by a new hash and date; it does not change the original upload events.

The adjacent CSV is a **dated inventory addendum**, not a silent overwrite of the frozen Table S2. Accession overlap, shared-profile differences and any exact PDT linkage must be reconciled before adopting these new outputs in combined manuscript analyses. No new study-wide total, unique-assembly total, linkage denominator or AMR–virulence endpoint is asserted by this deposit.

### Suggested supplementary-table note

The M_K5 values were supplied by a separate rerun deposited on 1 December 2026. The rerun includes 987 uniquely identified assembly inputs, 987 native Kleborate results and 20,138 raw hAMRonization rows (16,316 exact-distinct rows); all 987 assemblies were assigned ST11. The original P06 archive and its identical P28 reupload remain preserved as truncated historical payloads. These counts describe the dated rerun; frozen combined analyses retain their documented source scope.

## Provenance and verification

`environment.json` records Kleborate 3.2.4; every detailed-AMR row records CARD 3.2.9. The ten archived commands use the `kpsc` preset and `--trim_headers`. ZIP member timestamps are dated 1 December 2026 and do not encode a timezone. The deposited input/reference hashes are fingerprints; this ZIP does not include the corresponding genome FASTAs or reference database bytes.

Run from the repository root with Python 3.10 or later:

```bash
python3 scripts/verify_m_k5_rerun.py --report local_outputs/m-k5-verification.json
```

The verifier checks the exact ZIP identity, CRC, all supplied checksum entries, batch provenance and the consistency of merged outputs, identifiers and reported counts. It recomputes the inventory from the native tables without running the embedded runner or genome-annotation software. The report documents this verification scope. The frozen manuscript analyses are not rerun by this command.

## Reuse terms

The new reviewer documentation, verification script and workflow are covered by the explicitly scoped [MIT grant](../../LICENSE). The original supplied archive and native outputs retain their source terms. This addendum does not assign a blanket license to third-party annotations, reference databases or the archived runner.
