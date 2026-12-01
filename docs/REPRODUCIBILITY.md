# Reproducibility guide

## What is reproducible from this release

The data-processing workflow can be rerun without OpenMC or nuclear data:

```bash
python -m pip install -r requirements.txt
python scripts/verify_results.py
python scripts/analyze_subphase_I.py
python scripts/build_derived_tables.py
python scripts/make_plots.py
```

The first command verifies the supplied statepoints, material densities, settings, primary CSVs and nu-fission sanity check. The analysis script regenerates the primary CSVs. The derived-table script compares rebuilt derived tables with the shipped tables; use `--out-dir PATH` to write a separate copy. The plotting script writes improved figures under `results/plots/improved/`.

## What is not established

No OpenMC calculation was run during final repository preparation. The existing simulation outputs have not been reproduced from scratch in this release. To rerun simulations, install OpenMC 0.16.0 separately, obtain an OpenMC-format ENDF/B-VIII.0 library, set `OPENMC_CROSS_SECTIONS` to its `cross_sections.xml`, and consult the model and case-driver source files under `scripts/models/`, `scripts/run_subphase_I_cases.py` and the individual case directories. The supplied driver covers I.3–I.27; I.0, I.1 and I.2 have separate model scripts and require case-specific handling. A complete fresh rerun procedure has not been validated as part of this release. A rerun is a separate computational exercise and may overwrite outputs if directed to the original cases directory; use a fresh output directory.
