#!/usr/bin/env python3
"""Readability-improved figures for the Sub-phase I results (NEW script).

The generating script of the original figures in results/plots/ was not in the
supplied archive; those PNGs are preserved unchanged. This script draws
alternative versions of three of them from the CSV files only, into
results/plots/improved/. No values are modified.

  keff_by_case_errorbars.png     k_eff +/- 1 sigma (statistical, OpenMC k_combined)
  reactivity_effects_split.png   delta-rho vs I.0, full range + zoom on small effects
  fuel_tally_ratios_markers.png  U-235 / U-238 tally ratios to I.0 (markers, no connecting lines)

Sources: results/case_results.csv, results/reaction_tallies_all_cases.csv
Uncertainties are 1 sigma statistical only; delta-rho uncertainties assume
independent k estimates (see README, Limitations).
Usage: python scripts/make_plots.py [--results-dir DIR] [--out-dir DIR]
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
C_BUC, C_CAL, C_ALL, C_REF = "#1f77b4", "#7f7f7f", "#ff7f0e", "k"


def colours(n):
    return [C_ALL if x == 27 else C_CAL if x == 26 else C_BUC for x in n]


def legend_handles():
    from matplotlib.patches import Patch
    return [Patch(color=C_BUC, label="I.1-I.25 single BUC nuclide"),
            Patch(color=C_CAL, label="I.26 B-10 calibration"),
            Patch(color=C_ALL, label="I.27 all 25 BUC nuclides")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default=str(REPO_ROOT / "results"))
    ap.add_argument("--out-dir", default=str(REPO_ROOT / "results" / "plots" / "improved"))
    a = ap.parse_args()
    res, out = Path(a.results_dir), Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    cr = pd.read_csv(res / "case_results.csv")
    cr["n"] = cr.case_id.str[2:].astype(int)
    tl = pd.read_csv(res / "reaction_tallies_all_cases.csv")
    k0, s0 = cr.loc[cr.n == 0, ["k_eff", "sigma_k"]].iloc[0]

    # ---- 1. k_eff with error bars
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.axhspan(k0 - s0, k0 + s0, color="0.85", label="I.0 $\\pm1\\sigma$")
    ax.errorbar(cr.n, cr.k_eff, yerr=cr.sigma_k, fmt="none", ecolor="k", capsize=2, lw=1, zorder=2)
    ax.scatter(cr.n, cr.k_eff, c=colours(cr.n), zorder=3, s=36)
    ax.set_xticks(cr.n); ax.set_xticklabels(cr.case_id, rotation=55, ha="right")
    ax.set_ylabel("$k_\\mathrm{eff}$ (OpenMC combined estimator)")
    ax.set_title("Calculated $k_\\mathrm{eff}$ by case (error bars: 1$\\sigma$ statistical; may be smaller than markers)")
    ax.grid(axis="y", alpha=.3); ax.legend(handles=legend_handles(), loc="lower left", fontsize=8)
    fig.tight_layout(); fig.savefig(out / "keff_by_case_errorbars.png", dpi=200); plt.close(fig)

    # ---- 2. reactivity effects, full + zoom
    d = cr[cr.n > 0].copy()
    d["ratio"] = d.delta_rho_pcm_vs_I0.abs() / d.sigma_delta_rho_pcm_independent_assumption
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 9))
    a1.bar(d.n, d.delta_rho_pcm_vs_I0, yerr=d.sigma_delta_rho_pcm_independent_assumption,
           color=colours(d.n), capsize=2)
    a1.axhline(0, color="k", lw=.8)
    a1.set_title("(a) Reactivity change relative to I.0, full range")
    a1.set_ylabel("$\\Delta\\rho$ vs I.0 (pcm)")
    a1.legend(handles=legend_handles(), fontsize=8, loc="center left", bbox_to_anchor=(0.01, 0.45))
    big = d[d.delta_rho_pcm_vs_I0.abs() >= 3000]
    z = d[~d.n.isin(big.n)]
    a2.bar(z.n, z.delta_rho_pcm_vs_I0, yerr=z.sigma_delta_rho_pcm_independent_assumption,
           color=colours(z.n), capsize=2, edgecolor=["k" if r <= 3 else "none" for r in z.ratio])
    a2.axhline(0, color="k", lw=.8)
    a2.set_ylim(-3000, 3000)
    a2.set_title("(b) Zoom: cases with |$\\Delta\\rho$| < 3000 pcm "
                 f"(omitted: {', '.join(big.case_id)}); black outline = |$\\Delta\\rho$| $\\leq$ 3$\\sigma$")
    a2.set_ylabel("$\\Delta\\rho$ vs I.0 (pcm)")
    for ax in (a1, a2):
        ax.set_xticks(d.n); ax.set_xticklabels(d.case_id, rotation=55, ha="right"); ax.grid(axis="y", alpha=.3)
    fig.text(.01, .005, "$\\Delta\\rho$ = (1/$k_0$ - 1/$k_i$)$\\times10^5$ pcm; error bars assume independent $k$ estimates; "
             "statistical uncertainty only.", fontsize=8)
    fig.tight_layout(rect=(0, .02, 1, 1)); fig.savefig(out / "reactivity_effects_split.png", dpi=200); plt.close(fig)

    # ---- 3. fuel tally ratios
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharex=True)
    for ax, nuc in zip(axes, ["U235", "U238"]):
        for rxn, m, col in [("absorption", "o", "tab:blue"), ("nu-fission", "s", "tab:red")]:
            s = tl[(tl.nuclide == nuc) & (tl.reaction == rxn)].copy()
            s["n"] = s.case_id.str[2:].astype(int); s = s.sort_values("n")
            ref = s.loc[s.n == 0, "mean"].iloc[0]
            ax.scatter(s.n, s["mean"] / ref, marker=m, color=col, label=rxn, s=30)
        ax.axhline(1, color="k", lw=.8)
        ax.set_title(f"{nuc[0]}-{nuc[1:]}"); ax.set_xticks(cr.n)
        ax.set_xticklabels(cr.case_id, rotation=90, fontsize=7); ax.grid(alpha=.3); ax.legend(fontsize=8)
        ax.set_ylabel("score / I.0 score")
    fig.suptitle("Fuel reaction-rate tally ratios to I.0 (per source particle, not power-normalised; "
                 "cases are categories, not a series)", fontsize=10)
    fig.tight_layout(); fig.savefig(out / "fuel_tally_ratios_markers.png", dpi=200); plt.close(fig)
    print("Wrote 3 figures to", out)


if __name__ == "__main__":
    main()
