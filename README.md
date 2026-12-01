# OpenMC study of OECD/NEA small-sample reactivity experiments — Sub-phase I

This repository contains a 28-case OpenMC pin-cell study (I.0–I.27) exploring reactivity changes associated with burn-up-credit (BUC) nuclide perturbations in a UO₂ fuel composition. It includes model inputs, stored statepoints, extracted results, analysis and plotting scripts, and verification/audit notes.

**Scope:** These are calculated OpenMC results using ENDF/B-VIII.0. This repository does not include experimental data or benchmark reference values, and it does not claim independent benchmark validation. Uncertainties reported are statistical. See [limitations](docs/UNRESOLVED_PROBLEMS.md) and the [technical audit](docs/TECHNICAL_DATA_AUDIT.md).

## Why I did this

I wanted to get hands-on experience with Monte Carlo neutron transport and examine how individual and combined nuclide perturbations affect a UO₂ pin-cell calculation. I worked through the case inputs and outputs, consolidated the results, compared reaction-tally scores, and checked the stored data and analysis workflow. The audit also records issues I could not resolve within this work; those are part of the project rather than claims of validation.

## Cases

- **I.0:** reference fuel composition
- **I.1–I.25:** 25 individual BUC perturbations. I.16 changes the U-235 density (replacement), rather than simply adding U-235.
- **I.26:** separate B-10 calibration case
- **I.27:** combined case with the 25 BUC nuclides

## Model at a glance

| Parameter | Value |
|---|---|
| Model | UO₂ pin cell |
| Pin pitch | 1.26 cm |
| Fuel radius | 0.410 cm |
| Cladding outer radius | 0.475 cm |
| Axial height | 2.0 cm |
| Boundary conditions | Reflective on all six faces |
| Temperature | 300 K |
| Code recorded in statepoints | OpenMC 0.16.0 |
| Nuclear data | ENDF/B-VIII.0 |
| Particles per batch | 10,000 |
| Batches / inactive | 150 / 40 |
| Active batches | 110 |

<details>
<summary>Reference-cell geometry</summary>

![Reference pin-cell geometry](figures/oecd_reference_geometry.png)

</details>

## Results snapshot

- Reference I.0: **k = 1.387186629 ± 0.000771118**
- Combined I.27: **k = 1.039983609 ± 0.000859103**
- Combined I.27 reactivity change relative to I.0: **−24,067.0 pcm** (reported uncertainty uses the independent-estimate approximation)
- The two positive individual reactivity effects among I.1–I.25 are Pu-239 (I.20) and Pu-241 (I.22).

These values are from the stored calculations and are not benchmark-validation results. More detail and the full tables are in [analysis_report.md](report/analysis_report.md).

## Selected figures

<details>
<summary>Open plots</summary>

![Reactivity effects](results/plots/improved/reactivity_effects_split.png)

![Eigenvalues](results/plots/improved/keff_by_case_errorbars.png)

![Fuel tally ratios](results/plots/improved/fuel_tally_ratios_markers.png)

</details>

## Reproduce the analysis from the stored data

Python dependencies for analysis, verification and plots:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/verify_results.py
python scripts/analyze_subphase_I.py
python scripts/build_derived_tables.py
python scripts/make_plots.py
```

The analysis and verification scripts operate on the stored files. The verification report describes checks performed and their scope. To rerun the Monte Carlo simulations, install OpenMC 0.16.0 and obtain an OpenMC-format ENDF/B-VIII.0 library separately; set `OPENMC_CROSS_SECTIONS` to its `cross_sections.xml`. Simulation rerun instructions have **not been tested in this release**. See [reproducibility notes](docs/REPRODUCIBILITY.md).

## Repository map

- `cases/` — case inputs and saved outputs
- `models/` — reference model run files
- `scripts/` — case runner, extraction, analysis, plotting and audit scripts
- `results/` — CSV results, plots and nuclear-data audit materials
- `report/` — analysis report and data audit
- `docs/` — methods, verification, limitations, errata and file documentation

## Limitations worth knowing

- The benchmark specification document was not available for independent line-by-line verification of this model.
- ENDF/B-VIII.0 was used; the benchmark nuclear-data recommendation noted in the project scripts was not verified against the specification here.
- Reflective axial boundaries are an implementation choice; the model is a single pin cell with reflective boundaries on all six faces.
- The I.0–I.2 tally scope differs from I.3–I.27 for some tallies, including O-16. Avoid cross-group comparison of those scores.
- Propagated reactivity uncertainties assume independent eigenvalue estimates; covariance was not calculated.
- The stored simulations were not rerun during this repository preparation.

The full list is in [UNRESOLVED_PROBLEMS.md](docs/UNRESOLVED_PROBLEMS.md) and the [technical data audit](docs/TECHNICAL_DATA_AUDIT.md).

## Citation and reuse

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). The repository currently has **no license**; that means reuse permissions are not granted. See [`docs/LICENSING.md`](docs/LICENSING.md) before reusing or redistributing material.

## References

- P. K. Romano et al., “OpenMC: A state-of-the-art Monte Carlo code for research and development,” *Annals of Nuclear Energy*, 82 (2015), 90–97.
- D. A. Brown et al., “ENDF/B-VIII.0: The 8th Major Release of the Nuclear Reaction Data Library…,” *Nuclear Data Sheets*, 148 (2018), 1–142.
- OECD/NEA, *Calculational Benchmark for the Analysis of Small-Sample Reactivity Experiments*, specification update (February 2012). The document is cited for context; the present calculations have not been independently benchmark-validated against it.
