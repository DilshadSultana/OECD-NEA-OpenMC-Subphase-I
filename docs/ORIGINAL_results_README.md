> **Historical note:** This README is retained from the original results archive. Some filenames and directory assumptions below describe that earlier layout. For the current repository structure and tested analysis commands, use the root [README](../README.md) and [reproducibility guide](REPRODUCIBILITY.md). The legacy PDF is not included; `report/analysis_report.md` is the authoritative report. The current analysis script is `scripts/analyze_subphase_I.py`.

# OECD/NEA Small-Sample Reactivity Experiments — Sub-phase I

This directory contains the consolidated numerical results and preliminary interpretation of the 28 supplied OpenMC case folders (I.0–I.27).

## Contents
- `case_results.csv` — one row per case, with k-effective, propagated reactivity change and flux score.
- `reaction_tallies_all_cases.csv` — nuclide-specific absorption, nu-fission and scattering scores where present.
- `fuel_reaction_rate_comparison.csv` — U-235/U-238 absorption and nu-fission scores.
- `individual_BUC_isotope_effects.csv` — individual I.1–I.25 perturbations.
- `I26_B10_calibration_case.csv` — B-10 calibration case, separate from the 25 BUC nuclides.
- `I27_combined_case.csv` — all-25 combined case.
- `analysis_report.md` — methodology, findings and limitations (the defective legacy PDF is not included).
- `plots/` — figures generated from the supplied case results.
- `analyze_subphase_I.py` — analysis script in the original archive layout; the current script is `scripts/analyze_subphase_I.py`.

## Reproduction
Place this directory beside the 28 case folders, then run:

```bash
python analyze_subphase_I.py --case-root .
```

Dependencies: Python 3, `h5py`, `numpy`, `pandas`, and `matplotlib`.

The script reads I.0–I.2 directly from statepoint HDF5 files because their `summary.json` files are absent. For I.3–I.27 it reads `summary.json` and cross-checks those values against each statepoint.

## Important interpretation notes
- Reactivity change uses `Δρ = (1/k0 − 1/ki) × 10^5 pcm`.
- Propagated uncertainty assumes independent k estimates; covariance is not available. Every statepoint records random seed 1, so these uncertainties are approximate.
- Tally scores are per-source-particle OpenMC scores, not power-normalized reactions/s.
- I.16 is a U-235 density replacement case, not an additive isotope insertion.
- I.26 is B-10 calibration, not part of the 25 BUC nuclides.
- I.27 is the combined 25-nuclide case; individual reactivity effects are not additive.
- Nuclear data: ENDF/B-VIII.0. This differs from the benchmark's recommended ENDF/B-VII.0.
- The implementation uses reflective axial end planes as well as reflective radial boundaries; the axial treatment is an implementation choice.

See `analysis_report.md` for the complete discussion.
