# OECD/NEA Small-Sample Reactivity Experiments — Sub-phase I
## OpenMC results consolidation and preliminary interpretation

**Dataset analysed:** supplied OpenMC Sub-phase I case archive (I.0–I.27)  
**Case coverage:** I.0–I.27 (28 case directories)  
**Analysis status:** complete for the supplied case outputs; benchmark validation remains qualified as described below.

## 1. Executive results

- Reference case I.0: **k-eff = 1.387186629 ± 0.000771118**.
- Combined case I.27: **k-eff = 1.039983609 ± 0.000859103**.
- I.27 reactivity change relative to I.0: **-24,067.0 ± 89.0 pcm**.
- For individual BUC perturbations I.1–I.25, 22 of 25 effects exceed 3 times the propagated independent-run uncertainty, 2 lie between 2 and 3, and 1 are below 2.
- The largest positive individual effects are Pu-239 (I.20) and Pu-241 (I.22). The strongest negative effects are dominated by the U-235 replacement case I.16 and the Pu-240 case I.21, followed by Sm-149, Nd-143 and Rh-103.

## 2. Archive inventory and data integrity

The archive contains all 28 expected case directories. Statepoint files are present for all 28 cases. `summary.json` is absent for I.0, I.1 and I.2; their global tally and eigenvalue results were recovered directly from their statepoint HDF5 files. I.0 is read from the updated statepoint containing the added U-235 and U-238 `nu-fission` tallies.

For cases I.3–I.27, the summary JSON values were cross-checked against the corresponding statepoint files. **Statepoint cross-check mismatches: 0.** All 28 statepoints report the same run settings: 150 batches, 40 inactive batches, 10,000 particles per generation, and 110 active realizations. The random seed recorded in every statepoint is 1.

All 28 `geometry.xml` files are byte-identical, and all 28 `settings.xml` files are byte-identical. Case-to-case changes are therefore not due to differences in the exported geometry or settings files.

## 3. Reactivity methodology

Reactivity change is calculated as:

\[
\Delta\rho = \left(\frac{1}{k_0}-\frac{1}{k_i}\right)\times 10^5\quad\text{pcm}
\]

where \(k_0\) is the I.0 reference multiplication factor and \(k_i\) is the multiplication factor for the perturbed case. Positive values indicate an increase in reactivity relative to I.0; negative values indicate a decrease.

The reported uncertainty is propagated from the two eigenvalue standard deviations using:

\[
\sigma_{\Delta\rho} = 10^5\sqrt{\left(\frac{\sigma_0}{k_0^2}\right)^2+\left(\frac{\sigma_i}{k_i^2}\right)^2}
\]

This is an **independent-estimate approximation**. All statepoints record the same random seed (1), and covariance between estimates was not calculated. The uncertainty values should therefore not be treated as rigorous confidence intervals or as a formal hypothesis test.

## 4. Individual isotope effects

### Largest negative effects

| case_id   | label   |   delta_rho_pcm_vs_I0 |   sigma_delta_rho_pcm_independent_assumption |
|:----------|:--------|----------------------:|---------------------------------------------:|
| I.16      | U235    |              -32621.7 |                                        101.4 |
| I.21      | Pu240   |               -6596.3 |                                         71.8 |
| I.10      | Sm149   |               -1439.6 |                                         63.1 |
| I.7       | Nd143   |               -1400.1 |                                         64.7 |
| I.4       | Rh103   |               -1189.9 |                                         58.0 |

### Largest positive effects

| case_id   | label   |   delta_rho_pcm_vs_I0 |   sigma_delta_rho_pcm_independent_assumption |
|:----------|:--------|----------------------:|---------------------------------------------:|
| I.20      | Pu239   |                2624.9 |                                         57.9 |
| I.22      | Pu241   |                1903.4 |                                         57.9 |

Case I.16 is not a simple addition of U-235 to the reference fuel: it replaces the reference U-235 atom density (6.90×10⁻⁴ atoms/barn·cm) with 1.80×10⁻⁴ atoms/barn·cm. Its very large negative reactivity effect must be interpreted as a fissile U-235 density reduction, not as an ordinary absorber insertion.

I.26 is the B-10 calibration case and is not part of the 25 BUC isotope set. It is kept separate from the I.1–I.25 ranking.

Sm-147 (I.9) gives -39.8 ± 59.0 pcm, which is below 2 times the propagated uncertainty under the stated approximation. Pu-238 and Am-243 are between 2 and 3 times their propagated uncertainty.

## 5. Combined case I.27 and non-additivity

The sum of the 25 individual I.1–I.25 reactivity effects is **-45,013.1 pcm**, whereas the combined I.27 result is **-24,067.0 pcm**. The difference (combined minus summed individual effects) is **20,946.1 pcm**.

This difference is not, by itself, a model failure. Reactivity is nonlinear in the multiplication factor, and the combined composition changes the neutron spectrum and the competition among absorption, scattering and fission processes. Individual single-isotope perturbations are not expected to add linearly to the combined case.

### Reaction-rate interpretation in I.27

- U-235 absorption score changes by **-76.7%** relative to I.0.
- U-235 nu-fission score changes by **-76.8%**.
- U-238 absorption score changes by **-3.9%**.
- U-238 nu-fission score changes by **4.1%**.
- Total-neutron-flux score changes by **-2.5%**.

The combined I.27 fuel composition uses the reduced U-235 atom density of the I.16 specification. Consequently, the large reduction in U-235 absorption and neutron production is consistent with the U-235 replacement definition. In I.27, Pu-239, U-235 and Pu-241 account for **92.4%** of the summed nu-fission tally scores. Pu-239 is the largest contributor, followed by U-235 and Pu-241. These are tally-score contributions, not a direct decomposition of k-effective.

## 6. Tally interpretation and units

The tallies are OpenMC tracklength-estimator scores normalized per source particle. They are not power-normalized physical reaction rates (e.g. reactions/s), and should not be labelled as such. `nu-fission` represents neutron production from fission and is not interchangeable with the ordinary `fission` score.

The updated I.0 statepoint contains both ordinary fission and `nu-fission` scores for U-235 and U-238. Comparisons with the perturbed cases use the compatible `absorption` and `nu-fission` scores.

## 7. Benchmark and model limitations

1. The calculations use **ENDF/B-VIII.0**. The benchmark documentation recommends ENDF/B-VII.0 (with JEFF-3.1.1 discussed as an alternative). Results should be described as an OpenMC implementation using ENDF/B-VIII.0, not as an exact nuclear-data reproduction.
2. The model uses reflective radial boundaries and also reflective axial end planes. The benchmark specifies reflective radial boundaries; the axial reflective treatment is an implementation choice and should be disclosed.
3. The benchmark does not provide one universal reference k-effective target for this set of calculations. The computed I.0 value should not be declared validated merely by comparison with an invented target.
4. The current work covers Sub-phase I only. It does not establish completion of other benchmark sub-phases.
5. The propagated reactivity uncertainties assume independent eigenvalue estimates. The common recorded seed and unquantified covariance limit the interpretation of these uncertainty ratios.

## 8. GitHub / publication readiness

The repository includes the reference model source, case-specific input scripts, the case driver, exported OpenMC XML inputs, stored statepoints and the analysis workflow. The supplied results have been internally cross-checked against the stored statepoints. However, a fresh end-to-end simulation rerun was not performed during release preparation, and the rerun procedure has not been validated in this release. The benchmark-derived material provenance and reuse terms also remain subject to the licensing note in `docs/LICENSING.md`. This repository should therefore be described as an OpenMC computational implementation and results-analysis project, not as an independently validated benchmark reproduction.

## 9. Included outputs

- `case_results.csv`: all 28 case eigenvalues, reactivity changes and flux scores.
- `reaction_tallies_all_cases.csv`: all recovered nuclide/reaction tally scores.
- `fuel_reaction_rate_comparison.csv`: U-235/U-238 absorption and nu-fission across cases.
- `individual_BUC_isotope_effects.csv`: I.1–I.25 individual isotope effects.
- `I26_B10_calibration_case.csv`: separate calibration result.
- `I27_combined_case.csv`: combined case result.
- `plots/`: figures generated from these tables.
- `scripts/analyze_subphase_I.py`: extraction and analysis script for the supplied statepoints.
