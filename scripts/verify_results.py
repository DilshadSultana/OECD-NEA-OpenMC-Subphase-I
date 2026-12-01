#!/usr/bin/env python3
"""Independent integrity checks for the Sub-phase I archive (NEW; see docs/MODIFICATIONS.md).

Does NOT run OpenMC. It only re-reads existing outputs and checks:
  1. all 28 case folders and statepoints exist; run settings are uniform
  2. results/case_results.csv vs statepoint k, sigma_k, flux; Delta-rho recomputation
  3. results/reaction_tallies_all_cases.csv vs statepoint tallies
  4. fuel atom densities in each materials.xml vs the intended BUC table
  5. geometry.xml / settings.xml identical across cases
  6. sum of nu-fission tallies vs k (neutron-balance sanity check)
Exit status 0 only if every hard check passes.
Usage: python scripts/verify_results.py [--repo PATH]
"""
import argparse, hashlib, math, re, sys
from pathlib import Path
import xml.etree.ElementTree as ET
import h5py, pandas as pd

BUC = {1:("Mo95",5.3e-05),2:("Tc99",5.2e-05),3:("Ru101",5.1e-05),4:("Rh103",3.0e-05),5:("Ag109",4.0e-06),
 6:("Cs133",5.6e-05),7:("Nd143",3.7e-05),8:("Nd145",3.1e-05),9:("Sm147",4.9e-06),10:("Sm149",1.78e-07),
 11:("Sm150",1.4e-05),12:("Sm151",6.7e-07),13:("Sm152",5.4e-06),14:("Eu153",4.8e-06),15:("Gd155",1.0e-07),
 16:("U235",1.8e-04),17:("U236",1.0e-04),18:("Np237",1.5e-05),19:("Pu238",5.6e-06),20:("Pu239",1.4e-04),
 21:("Pu240",5.5e-05),22:("Pu241",3.6e-05),23:("Pu242",1.4e-05),24:("Am241",2.8e-06),25:("Am243",3.4e-06)}
BASE = {"U234":6.16e-06,"U235":6.9e-04,"U238":2.2e-02,"O16":4.54e-02}
FAILS = []
def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not ok: FAILS.append(name)

def expected(n):
    f = dict(BASE)
    if 1 <= n <= 25: f[BUC[n][0]] = BUC[n][1]
    elif n == 26: f["B10"] = 2.7e-06
    elif n == 27:
        for nm, d in BUC.values(): f[nm] = d
    return f

def read_sp(path):
    with h5py.File(path, "r") as h:
        n = int(h["n_realizations"][()]); k, sk = h["k_combined"][()]
        out = {"k":float(k), "sk":float(sk), "n":n, "seed":int(h["seed"][()]), "nb":int(h["n_batches"][()]),
               "ni":int(h["n_inactive"][()]), "np":int(h["n_particles"][()]),
               "ver":tuple(int(x) for x in h.attrs["openmc_version"]), "t":{}}
        for key in h["tallies"]:
            if not key.startswith("tally "): continue
            g = h["tallies"][key]; r = g["results"][()]
            if r.shape[0] != 1: continue          # skip spatial (mesh) tallies
            nucs = [x.decode() for x in g["nuclides"][()]]; sc = [x.decode() for x in g["score_bins"][()]]
            for i, nu in enumerate(nucs):
                for j, s in enumerate(sc):
                    tot, sq = r[0, i*len(sc)+j]
                    out["t"][(nu, s)] = (tot/n, math.sqrt(max((sq-tot*tot/n)/(n-1), 0)/n))
        return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]))
    repo = Path(ap.parse_args().repo)
    dirs = {}
    for d in (repo/"cases").glob("case_I*_*"):
        dirs[int(re.search(r"case_I(\d+)_", d.name).group(1))] = d
    check("28 case folders I.0-I.27", sorted(dirs) == list(range(28)), f"(found {len(dirs)})")
    miss = [n for n,d in dirs.items() if not (d/"statepoint.150.h5").is_file()]
    check("28 statepoints present", not miss, f"missing: {miss}" if miss else "")
    sp = {n: read_sp(d/"statepoint.150.h5") for n, d in dirs.items() if n not in miss}
    sett = {(v["nb"], v["ni"], v["np"], v["n"], v["seed"], v["ver"]) for v in sp.values()}
    check("uniform run settings", len(sett) == 1, str(sett))
    cr = pd.read_csv(repo/"results"/"case_results.csv"); cr["n"] = cr.case_id.str[2:].astype(int)
    check("case_results.csv has 28 rows", len(cr) == 28)
    k0, s0 = sp[0]["k"], sp[0]["sk"]; worst = 0.0; bad = []
    for _, r in cr.iterrows():
        s = sp[r.n]; fl = s["t"][("total","flux")]
        dr = 0.0 if r.n == 0 else (1/k0-1/s["k"])*1e5
        sdr = 0.0 if r.n == 0 else math.hypot(s0/k0**2, s["sk"]/s["k"]**2)*1e5
        for a, b in [(r.k_eff,s["k"]),(r.sigma_k,s["sk"]),(r.total_neutron_flux_score,fl[0]),
                     (r.sigma_total_neutron_flux_score,fl[1]),(r.delta_rho_pcm_vs_I0,dr),
                     (r.sigma_delta_rho_pcm_independent_assumption,sdr)]:
            worst = max(worst, abs(a-b)/max(abs(b),1e-30) if b else abs(a))
            if not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9): bad.append(r.case_id)
    check("case_results.csv == statepoints (k, sigma_k, flux, delta-rho)", not bad, f"max rel diff {worst:.1e}")
    tl = pd.read_csv(repo/"results"/"reaction_tallies_all_cases.csv"); tl["n"] = tl.case_id.str[2:].astype(int)
    bad = 0
    for _, r in tl.iterrows():
        m = sp[r.n]["t"].get((r.nuclide, r.reaction))
        if m is None or not math.isclose(m[0], r["mean"], rel_tol=1e-9, abs_tol=1e-15) or not math.isclose(m[1], r.std_dev, rel_tol=1e-9, abs_tol=1e-15): bad += 1
    check(f"reaction_tallies_all_cases.csv ({len(tl)} rows) == statepoints", bad == 0, f"{bad} mismatches")
    worst = 0.0; probs = []
    for n, d in dirs.items():
        fuel = [m for m in ET.parse(d/"materials.xml").getroot().findall("material") if "fuel" in m.get("name","").lower()][0]
        dens = fuel.find("density"); tot = 1.0 if dens.get("units") == "sum" else float(dens.get("value"))
        got = {x.get("name"): float(x.get("ao"))*tot for x in fuel.findall("nuclide")}; exp = expected(n)
        if set(got) != set(exp): probs.append(n); continue
        worst = max(worst, max(abs(got[k]-exp[k])/exp[k] for k in exp))
    check("fuel compositions == intended BUC table", not probs and worst < 1e-12, f"max rel dev {worst:.1e}")
    for f in ("geometry.xml", "settings.xml"):
        hs = {hashlib.sha256((d/f).read_bytes()).hexdigest() for d in dirs.values()}
        check(f"{f} identical in all cases", len(hs) == 1)
    nf = {n: sum(v[0] for (nu, s), v in sp[n]["t"].items() if s == "nu-fission") for n in sp}
    rel = max(abs(nf[n]-sp[n]["k"])/sp[n]["k"] for n in sp if n > 0)
    check("sum nu-fission tallies ~ k (I.1-I.27, tol 0.5%)", rel < 5e-3, f"max rel diff {rel:.2%}")
    print("\nRESULT:", "ALL CHECKS PASSED" if not FAILS else f"{len(FAILS)} CHECK(S) FAILED")
    sys.exit(1 if FAILS else 0)
if __name__ == "__main__": main()
