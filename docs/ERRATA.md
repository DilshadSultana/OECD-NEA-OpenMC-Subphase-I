# Errata and corrections

This release corrects documentation and future-run scripts without changing or rerunning any OpenMC simulation.

1. **I.1 reactivity sign:** the historical `cases/case_I1_Mo95/simulation_log.txt` printed +212.229 pcm. With the project convention Δρ = (1/k₀ − 1/kᵢ) × 10⁵ pcm, the statepoint-derived result is −212.053970 pcm using the stored full-precision reference k₀. The log is retained and marked as historical; consolidated results are unchanged.
2. **Positive effects table:** only I.20 (Pu-239) and I.22 (Pu-241) are positive among I.1–I.25. I.9 (Sm-147, −39.8 pcm) is the least-negative effect, not a positive effect.
3. **Reference precision:** future simulation scripts use the full-precision I.0 k and σ from the stored I.0 statepoint. Existing statepoints, CSV results and reported values are not rewritten.
4. **PDF glyph issue:** the defective legacy PDF was removed from the release. `report/analysis_report.md` is the authoritative report.
5. **Tally scope:** I.0–I.2 use fuel-material filters; I.3–I.27 use whole-geometry tallies. O-16 scores must not be compared across these groups. The uranium and BUC nuclide tallies used for the main conclusions are fuel nuclides.

No new physical result is claimed by these corrections.
