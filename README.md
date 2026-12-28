# Burnup-credit nuclide reactivity effects in a PWR pin cell (OpenMC)

A learning study based on Sub-phase I of the OECD/NEA Burn-up Credit Benchmark Phase VIII. I added 25 burnup-credit nuclides to a UO₂ pin cell, one at a time and then all together, and calculated the change in reactivity with OpenMC.

The results are compared below with the published NEA values. This is a code-to-code comparison, not an experimental validation.

## Model

| Parameter | Value |
|---|---|
| Pin pitch | 1.26 cm |
| Fuel / cladding outer radius | 0.410 / 0.475 cm |
| Boundaries | Reflective on all faces |
| Temperature | 300 K |
| Code and data | OpenMC 0.16.0, ENDF/B-VIII.0 |
| Histories | 10,000 particles, 150 batches (40 inactive) |

Cases: I.0 is the reference fuel, I.1–I.25 each change one nuclide, I.26 is a B-10 calibration case and I.27 combines all 25. I.16 lowers the U-235 density instead of adding a new nuclide.

## Results

- Reference: k = 1.38719 ± 0.00077
- All 25 nuclides (I.27): k = 1.03998 ± 0.00086, a change of -24,067 ± 89 pcm
- Sum of the 25 individual changes: -45,013 pcm, so the effects are far from additive
- Only Pu-239 (+2,625 pcm) and Pu-241 (+1,903 pcm) add reactivity
- Largest reductions: U-235 density change (-32,622 pcm), Pu-240 (-6,596 pcm), Sm-149 (-1,440 pcm)

## Comparison with the NEA benchmark

Reference: CEA TRIPOLI4 with ENDF/B-VII.0 (NEA/NSC/R(2016)2). This study uses ENDF/B-VIII.0.

- 23 of the 27 reactivity changes agree within 2σ of this study's statistical uncertainty
- I.4, I.19 and I.23 differ by 150 to 180 pcm
- I.27 differs by +433 pcm (-24,067 against -24,501 pcm)
- The causes of these differences have not been tested

See [the full comparison](report/benchmark_comparison.md).

![Reactivity change by case](results/plots/improved/reactivity_effects_split.png)

Full tables are in [the analysis report](report/analysis_report.md).

## Reproduce the analysis

```bash
pip install -r requirements.txt
python scripts/verify_results.py
python scripts/analyze_subphase_I.py
python scripts/build_derived_tables.py
python scripts/make_plots.py
```

These use the stored statepoints. Rerunning the simulations needs OpenMC and an ENDF/B-VIII.0 library (set `OPENMC_CROSS_SECTIONS`); the rerun procedure is untested.

## Limitations and AI use

See [methodology](docs/METHODOLOGY.md), [reproducibility](docs/REPRODUCIBILITY.md), and [AI assistance](docs/AI_ASSISTANCE.md).

## Reference

P. K. Romano et al., "OpenMC: A state-of-the-art Monte Carlo code for research and development," *Annals of Nuclear Energy* 82 (2015) 90–97.
