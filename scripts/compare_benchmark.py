#!/usr/bin/env python3
"""Compare OpenMC results with NEA/NSC/R(2016)2, Tables 3 and 17 (CEA columns)."""
from pathlib import Path
import pandas as pd

res = Path(__file__).resolve().parents[1] / "results"
ours = pd.read_csv(res / "case_results.csv")
ref = pd.read_csv(res / "benchmark_reference_values.csv")
d = ours.merge(ref, on="case_id", validate="one_to_one")

out = d[["case_id", "label", "k_eff", "k_tripoli4", "k_mcnp5"]].copy()
out["k_diff_vs_tripoli4_pcm"] = (1 / d.k_tripoli4 - 1 / d.k_eff) * 1e5
out["worth_openmc_pcm"] = d.delta_rho_pcm_vs_I0
out["sigma_pcm"] = d.sigma_delta_rho_pcm_independent_assumption
out["worth_tripoli4_pcm"] = d.worth_tripoli4_pcm
out["worth_mcnp5_pcm"] = d.worth_mcnp5_pcm
out["worth_diff_pcm"] = out.worth_openmc_pcm - out.worth_tripoli4_pcm
out["diff_over_sigma"] = out.worth_diff_pcm / out.sigma_pcm.where(out.sigma_pcm > 0)
out.to_csv(res / "benchmark_comparison.csv", index=False, float_format="%.6f")

cols = ["case_id", "label", "worth_openmc_pcm", "sigma_pcm", "worth_tripoli4_pcm", "worth_diff_pcm"]
lines = ["# Comparison with NEA Phase VIII Sub-phase I", "",
         "OpenMC with ENDF/B-VIII.0 against CEA TRIPOLI4 with ENDF/B-VII.0 (NEA/NSC/R(2016)2, Table 17). Values in pcm.", "",
         "| Case | Nuclide | OpenMC | 1σ | TRIPOLI4 | Difference |", "|---|---|---|---|---|---|"]
for r in out[cols].iloc[1:].itertuples(index=False):
    lines.append(f"| {r.case_id} | {r.label} | {r.worth_openmc_pcm:.0f} | {r.sigma_pcm:.0f} | {r.worth_tripoli4_pcm:.0f} | {r.worth_diff_pcm:+.0f} |")
(res.parent / "report" / "benchmark_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

x = out.iloc[1:]
print(out.k_diff_vs_tripoli4_pcm.agg(["mean", "min", "max"]))
print((x.diff_over_sigma.abs() < 2).sum(), "within 2 sigma;", (x.diff_over_sigma.abs() < 3).sum(), "within 3 sigma of", len(x))
print(x[x.diff_over_sigma.abs() >= 2][cols + ["diff_over_sigma"]].to_string())
