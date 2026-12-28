# Limitations

- The benchmark asked participants to use ENDF/B-VII.0. This study uses ENDF/B-VIII.0, and the effect of the library has not been separated from other causes of difference.
- The cladding follows the specification composition (Zr, Fe, Cr only).
- The specification is an axially infinite cell, modelled here with reflective axial planes.
- Cases I.0–I.2 use fuel-filtered tallies and I.3–I.27 use whole-geometry tallies. O-16 scores cannot be compared between the two groups.
- All runs use seed 1. Uncertainties on reactivity changes assume independent estimates and ignore covariance.
- `cases/case_I1_Mo95/simulation_log.txt` prints the I.1 reactivity change as +212.229 pcm. That sign is wrong; the value calculated from the statepoint is -212.054 pcm.
- Only case I.3 has been rerun with the current script; it reproduced the stored result.
