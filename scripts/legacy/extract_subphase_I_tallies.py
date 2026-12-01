import csv
import json
import math
import re
from pathlib import Path

import openmc

ROOT = Path(".")
I0_DIR = ROOT / "case_I0_tallies"
I0_STATEPOINT = I0_DIR / "statepoint.150.h5"

case_rows = []
tally_rows = []
errors = []

def number(value):
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def stat_pair(value):
    """Read a scalar or a {mean, std_dev} object."""
    if isinstance(value, dict):
        return number(value.get("mean")), number(value.get("std_dev"))
    return number(value), None

# ------------------------------------------------------------
# 1. REFERENCE CASE I.0: read directly from statepoint
# ------------------------------------------------------------

if not I0_STATEPOINT.exists():
    raise FileNotFoundError(I0_STATEPOINT)

with openmc.StatePoint(I0_STATEPOINT) as sp:
    k_obj = sp.keff
    k0 = number(getattr(k_obj, "nominal_value", k_obj))
    sigma_k0 = number(getattr(k_obj, "std_dev", None))

    i0_values = {}

    for tally in sp.tallies.values():
        name = tally.name

        if name == "total_neutron_flux":
            i0_values["total_neutron_flux"] = (
                number(tally.mean.flatten()[0]),
                number(tally.std_dev.flatten()[0])
            )

        match = re.fullmatch(
            r"(U235|U238)_(absorption|fission|nu-fission)", name
        )

        if match:
            nuclide, reaction = match.groups()
            i0_values[(nuclide, reaction)] = (
                number(tally.mean.flatten()[0]),
                number(tally.std_dev.flatten()[0])
            )

    required = [
        "total_neutron_flux",
        ("U235", "absorption"),
        ("U235", "nu-fission"),
        ("U238", "absorption"),
        ("U238", "nu-fission"),
    ]

    for item in required:
        if item not in i0_values:
            errors.append(f"I.0 missing tally: {item}")

    flux_mean, flux_sd = i0_values.get(
        "total_neutron_flux", (None, None)
    )

    case_rows.append({
        "case_id": "I.0",
        "label": "Reference",
        "k": k0,
        "sigma_k": sigma_k0,
        "total_neutron_flux": flux_mean,
        "sigma_flux": flux_sd,
        "delta_rho_pcm": 0.0,
        "sigma_delta_rho_pcm": 0.0,
        "status": "reference_statepoint"
    })

    for key, (mean, sd) in i0_values.items():
        if isinstance(key, tuple):
            nuclide, reaction = key
        else:
            continue

        tally_rows.append({
            "case_id": "I.0",
            "nuclide": nuclide,
            "reaction": reaction,
            "mean": mean,
            "std_dev": sd
        })

# ------------------------------------------------------------
# 2. PERTURBED CASES: read saved summary.json files
# ------------------------------------------------------------

summary_files = sorted(ROOT.glob("case_I*/summary.json"))

for path in summary_files:
    try:
        data = json.loads(path.read_text())

        folder_match = re.search(r"case_I(\d+)", path.parent.name)
        case_id = data.get("case_id")

        if not case_id and folder_match:
            case_id = f"I.{int(folder_match.group(1))}"

        if not case_id:
            errors.append(f"Cannot identify case: {path}")
            continue

        if case_id == "I.0":
            continue

        label = data.get("label", path.parent.name)

        flux_mean, flux_sd = stat_pair(
            data.get("total_neutron_flux")
        )

        k = number(data.get("k"))
        sigma_k = number(data.get("sigma_k"))

        delta_rho = number(
            data.get("delta_rho_pcm_vs_I0")
        )
        sigma_delta = number(
            data.get("sigma_delta_rho_pcm_independent")
        )

        case_rows.append({
            "case_id": case_id,
            "label": label,
            "k": k,
            "sigma_k": sigma_k,
            "total_neutron_flux": flux_mean,
            "sigma_flux": flux_sd,
            "delta_rho_pcm": delta_rho,
            "sigma_delta_rho_pcm": sigma_delta,
            "status": "summary_json"
        })

        reaction_tallies = data.get("reaction_rate_tallies", {})

        for nuclide, reactions in reaction_tallies.items():
            for reaction, values in reactions.items():
                if not isinstance(values, dict):
                    continue

                tally_rows.append({
                    "case_id": case_id,
                    "nuclide": nuclide,
                    "reaction": reaction,
                    "mean": number(values.get("mean")),
                    "std_dev": number(values.get("std_dev"))
                })

    except Exception as exc:
        errors.append(f"{path}: {exc}")

# ------------------------------------------------------------
# 3. SORT AND WRITE OUTPUTS
# ------------------------------------------------------------

def case_number(row):
    match = re.search(r"I\.(\d+)", row["case_id"])
    return int(match.group(1)) if match else 999

case_rows.sort(key=case_number)
tally_rows.sort(
    key=lambda r: (
        case_number(r),
        r["nuclide"],
        r["reaction"]
    )
)

def write_csv(filename, rows):
    if not rows:
        return
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

write_csv("subphase_I_case_comparison.csv", case_rows)
write_csv("subphase_I_reaction_tallies.csv", tally_rows)

# Focused comparison: U-235 and U-238 across cases
fuel_rows = [
    row for row in tally_rows
    if row["nuclide"] in ("U235", "U238")
    and row["reaction"] in ("absorption", "nu-fission")
]

write_csv("subphase_I_fuel_tally_comparison.csv", fuel_rows)

# ------------------------------------------------------------
# 4. COMPLETENESS AUDIT
# ------------------------------------------------------------

found_cases = {row["case_id"] for row in case_rows}
expected_cases = {f"I.{i}" for i in range(28)}
missing_cases = sorted(
    expected_cases - found_cases,
    key=lambda x: int(x.split(".")[1])
)

print("\n========== EXTRACTION REPORT ==========")
print("Case summary rows:", len(case_rows))
print("Reaction tally rows:", len(tally_rows))
print("Cases found:", ", ".join(row["case_id"] for row in case_rows))
print("Missing cases:", missing_cases if missing_cases else "None")

print("\nFiles created:")
print("1. subphase_I_case_comparison.csv")
print("2. subphase_I_reaction_tallies.csv")
print("3. subphase_I_fuel_tally_comparison.csv")

if errors:
    print("\nWARNINGS:")
    for error in errors:
        print("-", error)
else:
    print("\nNo extraction errors reported.")

print("\n======================================")
