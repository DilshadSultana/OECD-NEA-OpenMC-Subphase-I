# Modifications made during repository preparation

Existing statepoints and model XML inputs are unchanged. Text logs were path-redacted and the historical I.1 sign discrepancy was annotated; the analysis report table was corrected and its defective PDF was excluded. No simulation was rerun.

## Scripts changed
| File | Change | Numerical logic changed? |
|---|---|---|
| `scripts/analyze_subphase_I.py` (originally `results/analyze_subphase_I.py`) | Default paths now repo-relative (`cases/` in, `results/` out; `--case-root`, `--out-dir`); output dir created; docstring. Added the summary.json-vs-statepoint cross-check that the report claimed (compares k, σ_k, flux, every tally mean/σ at rel. tol 1e-9). Output columns changed to the schema of the shipped `case_results.csv` (adds `label`, `data_source`; renames `delta_rho_pcm`→`delta_rho_pcm_vs_I0`, `flux_score`→`total_neutron_flux_score`, `sigma_flux_score`→`sigma_total_neutron_flux_score`). | No. Regenerated CSVs are byte-identical to the shipped ones. |
| `scripts/run_subphase_I_cases.py` (originally `scripts/`) | Added `--cases-dir` (default `<repo>/cases`) and `--results-csv` (default `<repo>/work/…`, git-ignored); case folders no longer created beside the script; `--rerun` help warns it overwrites. Header comment. | No (not executed; OpenMC unavailable). |
| Moved only, unchanged | `scripts/models/oecd_pwr_reference.py`, `scripts/legacy/extract_subphase_I_tallies.py` (superseded; reads/writes the current directory), `scripts/nuclear_data/audit_nuclear_data*.py`, `inspect_zr96_negative_entries.py` (read `materials.xml` from the current directory and `$OPENMC_CROSS_SECTIONS`), per-case scripts left in their case folders. | — |

## Scripts added (new)
* `scripts/build_derived_tables.py` — reconstructs/checks the four derived CSVs from the two primary CSVs (their generator was missing). Default mode only compares; agreement ≤ 1.1×10⁻¹¹.
* `scripts/verify_results.py` — repeatable integrity checks (see VERIFICATION_REPORT).
* `scripts/make_plots.py` — three improved figures into `results/plots/improved/`.

## Files added
`README.md`, `CITATION.cff` (author name supplied in project context; version/date added; no affiliation or ORCID invented; no license asserted), `requirements.txt`, `.gitignore`, `docs/*`, `results/plots/improved/*.png`.

## Reorganisation (no content changed)
Original layout → repository layout is in `FILE_MANIFEST.md`. The original I.0 run (inputs + statepoint without reaction tallies) from `scripts/models/` was placed in `models/reference_I0_original_run/`, deliberately **not** named `case_I0_*` so the analysis script's `case_I0_*` lookup cannot pick it. Legacy runner CSVs → `results/legacy/`. Nuclear-data audit text → `results/nuclear_data/`. `results/README.md` → `docs/ORIGINAL_results_README.md`.

## Not carried over
12 files: one Windows `Zone.Identifier` artefact and 11 byte-identical duplicates (SHA-256 verified) — listed in `FILE_MANIFEST.md`.

## Documentation
`report/analysis_report.md` has the positive-effects table corrected and stale provenance wording updated. The defective-glyph PDF was excluded. Full corrections are listed in `docs/ERRATA.md`.

## Final release actions

- Full-precision reference k and σ were applied to future-run scripts; existing results were not modified.
- Machine-specific absolute paths were replaced with portable placeholders in text records.
- Added methodology, data dictionary, reproducibility, errata, release notes and licensing-status documentation.
- Revalidated primary and derived CSVs against the existing statepoints; no OpenMC runs were performed.
