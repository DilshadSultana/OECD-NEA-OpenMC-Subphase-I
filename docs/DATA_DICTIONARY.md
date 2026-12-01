# Data dictionary

## Primary tables

- `results/case_results.csv`: one row per case (28 rows); `k_eff` and `sigma_k` are OpenMC combined eigenvalue estimator and statistical standard deviation; `delta_rho_pcm_vs_I0` and `sigma_delta_rho_pcm_independent_assumption` are calculated reactivity change and first-order uncertainty under the independence assumption; total flux score is per source particle.
- `results/reaction_tallies_all_cases.csv`: 471 rows; `case_id`, `nuclide`, `reaction`, `mean`, `std_dev`. Scores are per source particle. Tally scope differs for O-16 in I.0–I.2 versus I.3–I.27.
- `results/individual_BUC_isotope_effects.csv`: 25 single-nuclide perturbations, I.1–I.25. I.16 is a U-235 density replacement.
- `results/I26_B10_calibration_case.csv`: separate B-10 calibration case; not one of the 25 BUC nuclides.
- `results/I27_combined_case.csv`: combined 25-nuclide case.
- `results/fuel_reaction_rate_comparison.csv`: U-235/U-238 absorption and nu-fission score comparison; per source particle.
- `results/legacy/`: superseded tables retained for traceability; not authoritative.

## File formats

- `statepoint.150.h5`, `summary.h5`: OpenMC HDF5 output.
- `summary.json`: extracted OpenMC summary metadata (present for I.3–I.27; absent for I.0–I.2).
- `geometry.xml`, `materials.xml`, `settings.xml`, `tallies.xml`: OpenMC model input/output XML.
- `tallies.out`: human-readable tally summary.
