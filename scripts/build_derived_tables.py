#!/usr/bin/env python3
"""Rebuild the derived Sub-phase I tables from the two primary CSV files.

NEW SCRIPT (added during repository packaging; see docs/MODIFICATIONS.md).
The generating code for the four derived tables below was not present in the
supplied archive. This script reconstructs them from

    results/case_results.csv                 (produced by analyze_subphase_I.py)
    results/reaction_tallies_all_cases.csv   (produced by analyze_subphase_I.py)

and writes / checks:

    results/individual_BUC_isotope_effects.csv   (I.1-I.25)
    results/I26_B10_calibration_case.csv         (I.26, B-10 calibration)
    results/I27_combined_case.csv                (I.27, all 25 BUC nuclides)
    results/fuel_reaction_rate_comparison.csv    (U-235/U-238 absorption & nu-fission)

Default mode is --check: the tables are rebuilt in memory and compared with the
files already shipped in results/. Nothing is overwritten. Use --out-dir to
write the rebuilt tables elsewhere. Rebuilt values agree with the shipped files
to floating-point round-off (<= ~1e-11 pcm for the reactivity columns).

Nothing here is a new physical calculation: every value is copied or taken
from the primary CSVs; the only arithmetic is the same
delta_rho = (1/k0 - 1/ki)*1e5 pcm already used in analyze_subphase_I.py.
"""
import argparse
import math
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]

I16_NOTE = ("U235 case replaces the reference U235 atom density; "
            "it is not an additive absorber insertion.")
I26_NOTE = "Calibration case; not one of the 25 BUC nuclides."


def case_number(case_id):
    return int(case_id.split(".")[1])


def build_tables(results_dir):
    cr = pd.read_csv(results_dir / "case_results.csv")
    tl = pd.read_csv(results_dir / "reaction_tallies_all_cases.csv")
    cr["n"] = cr["case_id"].map(case_number)
    cr = cr.set_index("n")
    k0, s0 = cr.loc[0, "k_eff"], cr.loc[0, "sigma_k"]

    def tally(case_id, nuclide, reaction):
        sel = tl[(tl.case_id == case_id) & (tl.nuclide == nuclide) & (tl.reaction == reaction)]
        if len(sel) != 1:
            raise KeyError(f"Expected exactly one tally row for {case_id}/{nuclide}/{reaction}, found {len(sel)}")
        return float(sel["mean"].iloc[0])

    def d_rho(n):
        k, s = cr.loc[n, "k_eff"], cr.loc[n, "sigma_k"]
        return (1 / k0 - 1 / k) * 1e5, math.sqrt((s0 / k0 ** 2) ** 2 + (s / k ** 2) ** 2) * 1e5

    # --- individual BUC effects, I.1-I.25
    rows = []
    for n in range(1, 26):
        cid, nuc = f"I.{n}", cr.loc[n, "label"]
        dr, sdr = d_rho(n)
        rows.append({
            "case_id": cid, "nuclide": nuc,
            "delta_rho_pcm": dr, "sigma_delta_rho_pcm": sdr,
            "isotope_absorption_individual_case": tally(cid, nuc, "absorption"),
            "isotope_nu_fission_individual_case": tally(cid, nuc, "nu-fission"),
            "interpretation_note": I16_NOTE if n == 16 else None,
        })
    individual = pd.DataFrame(rows)

    # --- I.26 calibration
    dr, sdr = d_rho(26)
    i26 = pd.DataFrame([{"case_id": "I.26", "nuclide": "B10 calibration",
                         "delta_rho_pcm": dr, "sigma_delta_rho_pcm": sdr, "note": I26_NOTE}])

    # --- I.27 combined
    dr, sdr = d_rho(27)
    i27 = pd.DataFrame([{"case_id": "I.27", "label": "All 25 BUC nuclides combined",
                         "k_eff": cr.loc[27, "k_eff"], "sigma_k": cr.loc[27, "sigma_k"],
                         "delta_rho_pcm": dr, "sigma_delta_rho_pcm": sdr}])

    # --- U-235 / U-238 comparison across all 28 cases
    fuel = tl[tl.nuclide.isin(["U235", "U238"]) & tl.reaction.isin(["absorption", "nu-fission"])]
    fuel = fuel[["case_id", "nuclide", "reaction", "mean", "std_dev"]].reset_index(drop=True)

    return {
        "individual_BUC_isotope_effects.csv": individual,
        "I26_B10_calibration_case.csv": i26,
        "I27_combined_case.csv": i27,
        "fuel_reaction_rate_comparison.csv": fuel,
    }


def compare(new, shipped_path, rtol=1e-12, atol=1e-9):
    old = pd.read_csv(shipped_path)
    if list(old.columns) != list(new.columns):
        return False, f"column mismatch: shipped={list(old.columns)} rebuilt={list(new.columns)}"
    if len(old) != len(new):
        return False, f"row count: shipped={len(old)} rebuilt={len(new)}"
    worst = 0.0
    for col in old.columns:
        if pd.api.types.is_numeric_dtype(old[col]):
            for a, b in zip(old[col], new[col]):
                if not math.isclose(a, b, rel_tol=rtol, abs_tol=atol):
                    return False, f"column {col}: {a!r} != {b!r}"
                worst = max(worst, abs(a - b))
        else:
            if not old[col].fillna("").astype(str).equals(new[col].fillna("").astype(str)):
                return False, f"text column {col} differs"
    return True, f"{len(new)} rows x {len(new.columns)} cols, max |abs diff| = {worst:.2e}"


def main():
    ap = argparse.ArgumentParser(description="Rebuild/check derived Sub-phase I tables.")
    ap.add_argument("--results-dir", default=str(REPO_ROOT / "results"),
                    help="directory holding case_results.csv etc. (default: <repo>/results)")
    ap.add_argument("--out-dir", default=None,
                    help="write rebuilt tables here instead of only checking")
    args = ap.parse_args()
    results = Path(args.results_dir)
    for needed in ("case_results.csv", "reaction_tallies_all_cases.csv"):
        if not (results / needed).is_file():
            sys.exit(f"Missing {results / needed}. Run scripts/analyze_subphase_I.py first.")

    tables = build_tables(results)
    status = 0
    for name, df in tables.items():
        shipped = results / name
        if shipped.is_file():
            ok, msg = compare(df, shipped)
            print(f"[{'OK' if ok else 'DIFF'}] {name}: {msg}")
            status |= 0 if ok else 1
        else:
            print(f"[NEW] {name}: {len(df)} rows (no shipped file to compare)")
        if args.out_dir:
            out = Path(args.out_dir)
            out.mkdir(parents=True, exist_ok=True)
            df.to_csv(out / name, index=False)
    if args.out_dir:
        print(f"Rebuilt tables written to {args.out_dir}")
    sys.exit(status)


if __name__ == "__main__":
    main()
