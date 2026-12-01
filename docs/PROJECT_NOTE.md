# Project note

I chose this project to build practical experience with OpenMC and Monte Carlo neutron transport in a nuclear-engineering context. The work uses a UO₂ pin-cell model and explores a reference case, 25 individual burn-up-credit nuclide perturbations, a separate B-10 case and a combined case.

The work included examining the input model and case compositions, extracting eigenvalue and reaction-tally results from stored statepoints, calculating reactivity changes, preparing comparison plots, and checking consistency between stored outputs and analysis files. The verification and audit work also identified unresolved items, including the benchmark specification not being independently checked, a difference in tally scope between early and later cases, and uncertainty estimates that do not include covariance.

I treat this as a learning and computational-analysis project, not as a validated benchmark result. The limitations are documented so that the calculations can be reviewed and extended.
