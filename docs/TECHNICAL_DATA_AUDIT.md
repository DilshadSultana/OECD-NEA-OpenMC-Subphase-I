# Technical data-integrity audit

Scope: the uploaded archive `figures.zip` (OpenMC Sub-phase I, cases I.0–I.27). **OpenMC and ENDF/B-VIII.0 were not available; no simulation was run.** "Verified" below means: re-read from the existing output files and compared. Labels: **ORIGINAL** = file as supplied; **RECALCULATED** = computed during this audit from original outputs; **INTERPRETED** = reading of the data.

## 1. Inventory of the supplied archive

278 files (316 zip entries incl. directories). By type: 120 XML, 58 HDF5 (`.h5`), 28 `tallies.out`, 25 `summary.json`, 11 text/log, 11 Python, 10 CSV, 7 PNG, 5 Markdown, 2 PDF, 1 Windows `Zone.Identifier` artefact.

| Item | Count |
|---|---|
| Simulation case folders (I.0–I.27) | 28 |
| Statepoint files (`statepoint.150.h5`) | 28 in cases + 1 original I.0 run in `scripts/models/` = 29 |
| `summary.h5` | 28 + 1 = 29 |
| Input XML per case | geometry, materials, settings, tallies (4 each) |
| `summary.json` | 25 (absent for I.0, I.1, I.2) |
| Python scripts | 11 (8 in scripts/results + 3 per-case) |
| CSV | 10 |
| Figures | 7 PNG (5 result plots, 1 geometry, 1 duplicate geometry) |
| Reports/docs | analysis_report (md+pdf) and DATA_AUDIT (each present twice, identical), `results/README.md` |

Duplicates (SHA-256 verified byte-identical; 12 surplus files not carried into the repository, mapping in `FILE_MANIFEST.md`): `report/` vs `results/` copies of analysis_report.md/.pdf and DATA_AUDIT.md; `scripts/` vs `scripts/models/` copies of materials/plots XML, `oecd_pwr_reference.py`, geometry PNG, nuclear-data audit and Zr-96 text files; `scripts/geometry.xml`/`settings.xml` equal the per-case ones. The two I.0 statepoints (`scripts/models/` original, `cases/case_I0_tallies/` re-run with tallies) are **different files** and both are kept.

Inconsistencies between documentation and the archive: the original `results/README.md` and report refer to an archive named `case_I24_Am241.zip` and to files at the archive root (stale provenance); the report states that summary values were "cross-checked against statepoints", but the supplied analysis script contained no such check (now added; see MODIFICATIONS).

## 2. Model, materials, settings (ORIGINAL files read)

Geometry, materials and run settings are as described in the README §3–§5. **Verified:** `geometry.xml` and `settings.xml` are byte-identical in all 28 cases and equal to the originals in `scripts/`; the I.0 `materials.xml` equals the `scripts/` copy; the non-fuel materials (air gap, Zircaloy, water) are identical in every case; fuel atom densities in all 28 `materials.xml` match the BUC table of `run_subphase_I_cases.py` (and the B-10 density) with max relative deviation 1.6×10⁻¹⁶ (RECALCULATED). I.1/I.2 `materials.xml` use `<density units="sum">` with absolute densities, I.3+ use normalised `ao` with a total density; both are equivalent.

Observations (not verifiable against a benchmark specification, which is not in the archive): the material named "Zircaloy-4" contains Zr, Fe, Cr only (no Sn); the I.16 case replaces (not adds to) U-235; all faces are reflective, so the eigenvalue is k∞.

Nuclear data: statepoints/`summary.json` report ENDF/B-VIII.0. The corrected data audit (ORIGINAL, `results/nuclear_data/nuclear_data_audit_corrected.txt`) confirms library files for the 19 nuclides of I.0 on the author's machine; the BUC/B-10 nuclides were not audited (the cases ran, so data existed). The earlier `nuclear_data_audit.txt` reports "Exists: False" through a relative-path error and is superseded. Zr-96 has negative values in the URR heating-number column (`zr96_negative_entries.txt`); impact on k not assessed.

Run parameters (read from all 28 statepoints): 150 batches, 40 inactive, 10 000 particles, seed 1, OpenMC 0.16.0 — uniform.

## 3. Independent numerical cross-checks (RECALCULATED, all reproducible with `scripts/verify_results.py`)

| Check | Result |
|---|---|
| `case_results.csv` k, σ_k, flux vs statepoint HDF5 | max abs diff ≤ 1.4×10⁻¹³ (all 28) |
| Δρ and σ(Δρ) recomputed from statepoint k | agree; max rel diff 9×10⁻¹² |
| `reaction_tallies_all_cases.csv` (471 rows) vs statepoints | 0 mismatches (≤ 1e-9 rel) |
| `summary.json` (25 cases) vs statepoints, incl. all tallies | 0 mismatches |
| `tallies.out` (492 values) vs CSV | 0 mismatches at print precision (6 s.f.) |
| Σ nu-fission tallies vs k | within 0.19 % for I.1–I.27 |
| Regenerating the two primary CSVs with the repaired script | byte-identical |
| Derived CSVs rebuilt from primary CSVs | agree to ≤ 1.1×10⁻¹¹ (roundoff) |

`k_combined` differs from the plain mean of active per-generation k by up to 0.0026; this is expected (combined collision/absorption/track-length estimator) and is not a discrepancy.

## 4. Discrepancies and findings

| # | Finding | Effect on published conclusions |
|---|---|---|
| D1 | **Tally scope**: I.0–I.2 tallies carry a neutron-particle filter and a fuel-material filter; I.3–I.27 have no filters (whole geometry). Nuclides present only in fuel (U-234/235/238, all BUC nuclides) are unaffected. **O-16** is also in water: O-16 scatter ≈ 1.88 (I.1–I.2) vs ≈ 4.2 (I.3+), absorption 0.00198 vs 0.00423 (ratio 2.1–2.2). All 81 O-16 rows sit in one column of `reaction_tallies_all_cases.csv`. | None (O-16 not used in report/figures). O-16 rows must not be compared across I.0–I.2 vs I.3+. |
| D2 | **Sign** in I.1: `simulation_log.txt` and `cases/case_I1_Mo95/results/case_I1_summary.txt` give "+212.229 pcm"; the current I.1 script formula and all consolidated tables give −212.05 (rounded-K0 value −212.23). I.1's stored outputs appear to predate a sign correction (inference; the I.2 script comments "Correct sign"). | None for tables; the I.1 stored text is stale. |
| D3 | `analysis_report.md` "Largest positive effects" has 3 rows; only I.20 (+2 624.9) and I.22 (+1 903.4) are positive. Row 3 (Sm-147, −39.8 pcm) is the least negative effect. | Labelling error only. |
| D4 | The original report PDF was a one-page condensation with missing glyphs (Δ, superscript minus/exponents render blank). | The defective PDF is excluded from this release; `report/analysis_report.md` is authoritative. |
| D5 | Legacy `subphase_I_results.csv` uses the rounded K0 = 1.38719: Δρ differs from the final values by ≤ 0.19 pcm (≪ σ ≈ 60 pcm) and gives the reference I.0 row a non-zero σ(Δρ) = 56.6 pcm (it is the reference). `subphase_I_case_comparison.csv`, `subphase_I_reaction_tallies.csv` omit I.1–I.2 (26 cases, 447 rows vs 471). CRLF line endings. | Superseded; kept under `results/legacy/`. |
| D6 | Generating scripts of the derived CSVs and of all 5 plots were not supplied. | Reconstructed (`build_derived_tables.py`); plots checked visually. |
| D7 | Shipped `analyze_subphase_I.py` produced a different column schema than the shipped `case_results.csv` (no `label`, `data_source`; different names). | Fixed; now byte-identical output. |
| D8 | I.1/I.2 per-case scripts cannot be re-run in their case folders (they add nuclides to the existing XML and refuse duplicates). Runner covers I.3–I.27 only; its output location was beside the script. | Documented; runner paths made repo-relative. |
| D9 | Original logs and nuclear-data audit text contained machine-specific paths and a local username. | Machine-specific paths and usernames were redacted from text and source files in the release copy. |
| D10 | The original runner and I.1/I.2 scripts used rounded reference constants. | Future-run scripts now use full-precision reference values from the stored I.0 statepoint; existing simulation outputs were not rerun or rewritten. |

## 5. Uncertainty treatment

σ_k is OpenMC's `k_combined` standard deviation. Tally σ is the standard error over 110 active batches (formula reproduced; matches). σ(Δρ) = 10⁵√[(σ₀/k₀²)²+(σᵢ/kᵢ²)²] is mathematically the first-order propagation **for independent estimates**. All cases share seed 1, so independence is an assumption. As a proxy, the Pearson correlation of per-generation k between I.0 and each other case was computed (110 active generations): mean r = 0.014, max |r| = 0.25 (3 of 27 outside ±0.19, ≈ chance level). This does not prove independence of the combined estimators. Lag-1 autocorrelation of I.0 per-generation k is −0.20, so batch-to-batch independence of σ_k was not assessed further. Only statistical uncertainty is considered: no nuclear-data, geometry, composition or temperature uncertainty. The "3σ" classification in the report (22/2/1 for >3σ, 2–3σ, <2σ) was reproduced; effects ≤ 3σ are I.9 (Sm-147), I.19 (Pu-238), I.25 (Am-243).

## 6. Physical-quantity distinctions

* Tallies are **per source particle** (not per fission, not power-normalised); the I.16 U-238 absorption ratio to I.0 is 1.49 per source particle. It would be different with another normalisation (per k-scaled or per fission); no mechanism is concluded here.
* Absorption, scatter, fission and nu-fission scores are distinct and should not be summed. Fission neutron production (nu-fission) summed over nuclides equals k to within 0.19 %.
* I.16 is a density *replacement*; the sum of single-nuclide Δρ (−45 013.1 pcm) includes it and cannot be compared like-for-like with I.27 (−24 067.0 pcm); Δρ is nonlinear in k.
* I.26 (B-10) is a calibration case, not a BUC nuclide.

## 7. Figures (§4 of the task)

Original five result figures were inspected against the CSV values (I.16, I.20, I.21, I.27 magnitudes, U-238 ratio 1.49 for I.16, U-235 ratio 0.233 for I.27, top-isotope bars of I.27 vs tallies): consistent. Issues: no error bars on the k_eff plot (σ ≈ 8×10⁻⁴, below marker size); the Δρ plot's 32 000 pcm range hides the 22 small effects and does not distinguish I.26/I.27; the tally-ratio plot joins unrelated cases with lines; geometry plot has no scale or legend. Improved versions are in `results/plots/improved/`; originals are untouched.

## 8. Errata for `report/analysis_report.md`

1. "Largest positive effects" table: see D3. 2. Provenance sentence referring to `case_I24_Am241.zip` is stale. 3. The statement that values were cross-checked against statepoints was made without supplied code; the check has now been performed (0 mismatches). All other numbers in the report were reproduced (sums, percentages, 92.4 % nu-fission share, 22/2/1 counts).


## Current release addendum (2026-12-01)

The following items from the initial audit were addressed in release 1.0.0:

- D2: historical I.1 log retained with a clear sign-error notice; the statepoint-derived result remains −212.053970 pcm. The per-case script now uses full-precision I.0 k and σ.
- D3: the erroneous Sm-147 row was removed from the largest-positive-effects table; only I.20 and I.22 are positive.
- D4: the glyph-defective PDF was excluded; `report/analysis_report.md` is authoritative.
- D9: machine-specific paths were redacted from text logs and audit text.
- D10: future-run driver and I.1/I.2 scripts now use full-precision reference constants.

The scientific limitations in Sections 5–6 remain. No OpenMC simulation was rerun; existing HDF5 statepoints and numerical CSVs were not changed.
