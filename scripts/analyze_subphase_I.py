#!/usr/bin/env python3
"""Consolidate OECD/NEA Sub-phase I OpenMC case outputs.

Reads the 28 case folders (I.0-I.27) under ``cases/`` and writes
``case_results.csv`` and ``reaction_tallies_all_cases.csv`` to ``results/``.

Repository-packaging change (see docs/MODIFICATIONS.md): the original script
read and wrote in the current directory (``--case-root .``). The numerical
logic below (statepoint reading, reactivity and uncertainty formulas) is
unchanged; only the default input/output locations and the output-directory
handling were changed to be repository-relative.

Usage (from any directory)::

    python scripts/analyze_subphase_I.py
    python scripts/analyze_subphase_I.py --case-root path/to/cases --out-dir path/to/out
"""
import argparse, json, math, re
from pathlib import Path
import h5py
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]


def read_statepoint(path):
    with h5py.File(path, "r") as h:
        n = int(h["n_realizations"][()])
        k, sk = map(float, h["k_combined"][()])
        result = {"k": k, "sigma_k": sk, "flux": None, "tallies": {}}
        for key in h["tallies"]:
            if not key.startswith("tally "):
                continue
            g = h["tallies"][key]
            name = g["name"][()].decode()
            nuclides = [x.decode() for x in g["nuclides"][()]]
            scores = [x.decode() for x in g["score_bins"][()]]
            arr = g["results"][()]
            if arr.shape[0] != 1:
                continue
            for ni, nuc in enumerate(nuclides):
                for si, score in enumerate(scores):
                    total, total_sq = arr.reshape(-1, 2)[ni*len(scores)+si]
                    mean = total/n
                    variance = (total_sq-total*total/n)/(n-1)
                    sd = math.sqrt(max(variance, 0)/n)
                    val = {"mean": float(mean), "std_dev": float(sd)}
                    if name == "total_neutron_flux":
                        result["flux"] = val
                    else:
                        result["tallies"].setdefault(nuc,{})[score] = val
        return result

def main():
    ap=argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--case-root", default=str(REPO_ROOT/"cases"),
                    help="directory containing the case_I*_* folders (default: <repo>/cases)")
    ap.add_argument("--out-dir", default=str(REPO_ROOT/"results"),
                    help="directory for the CSV outputs (default: <repo>/results)")
    args=ap.parse_args()
    root=Path(args.case_root)
    out=Path(args.out_dir)
    if not root.is_dir():
        raise FileNotFoundError(f"Case directory not found: {root}")
    out.mkdir(parents=True, exist_ok=True)
    cases={}
    for i in range(3):
        folder=next(root.glob(f"case_I{i}_*"),None)
        if folder is None and i==0:
            folder=next(root.glob("case_I0*"),None)
        if folder is None: raise FileNotFoundError(f"Missing I.{i} case folder")
        cases[f"I.{i}"]=read_statepoint(folder/"statepoint.150.h5")
        cases[f"I.{i}"]["label"]="Reference" if i==0 else folder.name.split("_",2)[2]
        cases[f"I.{i}"]["data_source"]="statepoint"
    n_mismatch=0
    for p in sorted(root.glob("case_I*/summary.json")):
        d=json.loads(p.read_text())
        entry={"k":float(d["k"]),"sigma_k":float(d["sigma_k"]),"label":d["label"],
               "flux":d["total_neutron_flux"],"tallies":d["reaction_rate_tallies"]}
        # Cross-check every summary.json value against the statepoint in the same folder.
        sp_path=p.parent/"statepoint.150.h5"
        mism=[]
        if sp_path.is_file():
            sp=read_statepoint(sp_path)
            close=lambda a,b: math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-15)
            if not close(entry["k"],sp["k"]): mism.append("k")
            if not close(entry["sigma_k"],sp["sigma_k"]): mism.append("sigma_k")
            for key in ("mean","std_dev"):
                if not close(entry["flux"][key],sp["flux"][key]): mism.append("flux_"+key)
            for nuc,reactions in entry["tallies"].items():
                for rxn,v in reactions.items():
                    ref=sp["tallies"].get(nuc,{}).get(rxn)
                    if ref is None or not close(v["mean"],ref["mean"]) or not close(v["std_dev"],ref["std_dev"]):
                        mism.append(f"{nuc}/{rxn}")
            entry["data_source"]="summary.json (cross-checked against statepoint)" if not mism else "summary.json (MISMATCH vs statepoint: "+";".join(mism)+")"
        else:
            mism.append("statepoint missing")
            entry["data_source"]="summary.json (statepoint missing; NOT cross-checked)"
        if mism:
            n_mismatch+=1
            print(f"WARNING {d["case_id"]}: summary.json vs statepoint mismatch: {mism}")
        cases[d["case_id"]]=entry
    print(f"summary.json cross-check: {len(list(root.glob("case_I*/summary.json")))} files, {n_mismatch} with mismatches")
    if set(cases)!={f"I.{i}" for i in range(28)}:
        raise RuntimeError("Expected cases I.0 through I.27; found: "+", ".join(sorted(cases)))
    k0,sk0=cases["I.0"]["k"],cases["I.0"]["sigma_k"]
    rows=[]; tallies=[]
    for i in range(28):
        cid=f"I.{i}"; d=cases[cid]; k,sk=d["k"],d["sigma_k"]
        dr=0.0 if i==0 else (1/k0-1/k)*1e5
        sdr=0.0 if i==0 else math.sqrt((sk0/k0**2)**2+(sk/k**2)**2)*1e5
        rows.append({"case_id":cid,"label":d["label"],"k_eff":k,"sigma_k":sk,
                     "delta_rho_pcm_vs_I0":dr,
                     "sigma_delta_rho_pcm_independent_assumption":sdr,
                     "total_neutron_flux_score":d["flux"]["mean"],
                     "sigma_total_neutron_flux_score":d["flux"]["std_dev"],
                     "data_source":d["data_source"]})
        for nuc,reactions in d["tallies"].items():
            for rxn,v in reactions.items():
                tallies.append({"case_id":cid,"nuclide":nuc,"reaction":rxn,
                                "mean":v["mean"],"std_dev":v["std_dev"]})
    pd.DataFrame(rows).to_csv(out/"case_results.csv",index=False)
    pd.DataFrame(tallies).to_csv(out/"reaction_tallies_all_cases.csv",index=False)
    print(f"Extracted {len(rows)} cases and {len(tallies)} reaction-tally rows -> {out}")
if __name__=="__main__": main()
