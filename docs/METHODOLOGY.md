# Methodology and computational scope

## Study design

The supplied work models a single UO₂ pin cell with reflective boundaries and evaluates 28 computational cases: I.0 reference; I.1–I.25 individual BUC nuclide perturbations; I.26 B-10 calibration; I.27 all 25 BUC nuclides together. I.16 replaces the reference U-235 atom density; it is not an additive insertion.

## Model and run settings

- Fuel radius 0.410 cm; gap outer radius 0.418 cm; cladding outer radius 0.475 cm; pitch 1.26 cm; axial extent −1 to +1 cm.
- Reflective x, y and z boundaries. Axial reflection is an implementation choice; the benchmark's stated radial boundary treatment is not a full independent validation of this model.
- 300 K; 150 batches; 40 inactive; 10,000 particles per generation; seed 1; 110 active batches.
- OpenMC 0.16.0; ENDF/B-VIII.0 continuous-energy data. The benchmark recommendation recorded in the project history is ENDF/B-VII.0; the effect of this library difference has not been quantified.

## Reactivity and uncertainty

Δρᵢ = (1/k₀ − 1/kᵢ) × 10⁵ pcm. The reported propagated uncertainty is σ(Δρ) = 10⁵ √[(σ₀/k₀²)² + (σᵢ/kᵢ²)²], an independent-estimate approximation. Covariance between estimates was not calculated.

## Tally scope

Tallies are OpenMC scores per source particle, not physical rates per second or power-normalised quantities. I.0–I.2 tally filters restrict scores to fuel; I.3–I.27 use whole-geometry scores. O-16 is present in fuel, gap and moderator, so its values across these scope groups are not comparable. Do not infer reaction mechanisms from unnormalised score shares.

## Reproduction status

This release checks and analyses existing statepoints; it does not rerun simulations. Re-running requires OpenMC 0.16.0 and an external ENDF/B-VIII.0 HDF5 library. Benchmark-specification agreement, cross-library sensitivity and experimental validation are outside the demonstrated scope.
