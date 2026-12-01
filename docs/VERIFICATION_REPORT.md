# Final repository verification report — release 1.0.0

**Verification date:** 2026-12-01  
**Scope:** repository files, existing OpenMC statepoints, CSV analysis, derived tables, plotting, Python syntax and ZIP packaging.  
**Important:** no OpenMC simulation was rerun. This report verifies internal consistency of the supplied computational outputs; it does not establish independent benchmark validation or experimental validation.

## Environment

- Python 3 (container environment)
- NumPy 2.3.5
- pandas 2.2.3
- h5py 3.15.1
- Matplotlib 3.10.8
- OpenMC was not invoked during release preparation.

## Checks performed

| Check | Result |
|---|---|
| Outer uploaded ZIP integrity | Pass |
| Inner repository ZIP integrity | Pass |
| Case directories I.0–I.27 | 28/28 present |
| `statepoint.150.h5` files | 28/28 present |
| `summary.json` files | 25 present; I.0–I.2 are absent in the supplied data and are read directly from statepoints |
| Python source compilation | All Python files compile |
| `scripts/verify_results.py` | All 10 checks passed |
| Primary CSV vs statepoints | 28/28 cases consistent; maximum relative difference reported by verifier: 9.2×10⁻¹² |
| Reaction tally CSV vs statepoints | 471 rows; 0 mismatches |
| Summary JSON vs statepoints | 25 files; 0 mismatches |
| Fuel compositions vs case specification table | Maximum relative deviation 1.6×10⁻¹⁶ |
| Geometry and settings XML consistency | Pass; identical across 28 cases |
| Nu-fission sum sanity check | Maximum relative difference 0.19% for I.1–I.27 |
| Primary CSV regeneration | Both primary CSVs byte-identical to shipped versions |
| Derived CSV reconstruction | 4/4 tables agree within floating-point roundoff (≤1.11×10⁻¹¹ absolute difference) |
| Improved plot generation | 3/3 plots generated successfully |
| Local path / username scan in text and source files | No matches |
| Citation metadata | YAML parses; CFF schema validator was not available in the environment |
| Final ZIP extraction test | Pass (see release delivery) |

## Corrections applied in this release

- Future-run scripts now use full-precision I.0 reference eigenvalue and standard deviation from the stored reference statepoint.
- Historical I.1 log's positive reactivity sign is annotated as an error; the consolidated statepoint-derived value remains −212.053970 pcm.
- The largest-positive-effects table now lists only I.20 and I.22.
- Machine-specific paths in text logs and audit records were redacted to portable placeholders.
- The defective-glyph PDF was excluded; `report/analysis_report.md` is authoritative.
- Added methodology, data dictionary, reproducibility, errata, release notes and licensing-status documentation.
- Corrected the analysis report to describe the included model and driver sources while distinguishing stored-output analysis from an untested fresh simulation rerun.
- Corrected stale README path/section references, clarified the historical results README, aligned dependency-version notes with the recorded verification environment, and updated the file manifest and audit dispositions for the excluded legacy PDF and redacted local paths.

## Not verified / remaining scientific limitations

1. No OpenMC simulations were rerun; reproducibility of the existing statepoints from scratch is not demonstrated by this release.
2. Agreement of geometry, material compositions and BUC densities with the official benchmark specification has not been independently checked against the complete specification.
3. ENDF/B-VIII.0 was used; the benchmark recommendation cited in the project is ENDF/B-VII.0. The library difference was not quantified.
4. Reflective axial end planes are an implementation choice; their effect was not studied.
5. Reactivity uncertainty propagation assumes independent estimates; covariance was not calculated.
6. O-16 tally scope differs between I.0–I.2 and I.3–I.27; cross-group O-16 comparisons are invalid.
7. No experimental validation or benchmark agreement is claimed.
8. No license is asserted; see `LICENSING.md`.

## Interpretation

The results and derived tables are internally consistent with the supplied statepoints and summary outputs under the checks listed above. This is a computational data-analysis portfolio project, not a validated reactor design, safety analysis, or benchmark qualification study.
