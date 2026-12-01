#!/usr/bin/env python3

# Packaging change (docs/MODIFICATIONS.md): case/CSV locations are now repo-relative via
# --cases-dir / --results-csv; simulation logic is unchanged. Requires OpenMC + OPENMC_CROSS_SECTIONS.
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import sys

# ------------------------------------------------------------
# REFERENCE CASE I.0: previously completed simulation
# ------------------------------------------------------------

K0 = 1.3871866292253618
SIGMA_K0 = 0.0007711183474082495

COMPLETED = {
    0: ("Reference", 1.3871866292253618, 0.0007711183474082495),
    1: ("Mo95",      1.3831180707884394, 0.0007878188997300739),
    2: ("Tc99",      1.3786603387822445, 0.0009416917245815744),
}

# ------------------------------------------------------------
# OFFICIAL SUB-PHASE I BUC NUCLIDE CONCENTRATIONS
# Units: atoms/barn-cm
# ------------------------------------------------------------

BUC = {
    1:  ("Mo95",  5.300e-05),
    2:  ("Tc99",  5.200e-05),
    3:  ("Ru101", 5.100e-05),
    4:  ("Rh103", 3.000e-05),
    5:  ("Ag109", 4.000e-06),
    6:  ("Cs133", 5.600e-05),
    7:  ("Nd143", 3.700e-05),
    8:  ("Nd145", 3.100e-05),
    9:  ("Sm147", 4.900e-06),
    10: ("Sm149", 1.780e-07),
    11: ("Sm150", 1.400e-05),
    12: ("Sm151", 6.700e-07),
    13: ("Sm152", 5.400e-06),
    14: ("Eu153", 4.800e-06),
    15: ("Gd155", 1.000e-07),
    16: ("U235",  1.800e-04),
    17: ("U236",  1.000e-04),
    18: ("Np237", 1.500e-05),
    19: ("Pu238", 5.600e-06),
    20: ("Pu239", 1.400e-04),
    21: ("Pu240", 5.500e-05),
    22: ("Pu241", 3.600e-05),
    23: ("Pu242", 1.400e-05),
    24: ("Am241", 2.800e-06),
    25: ("Am243", 3.400e-06),
}

B10 = ("B10", 2.700e-06)

BASE_FUEL = {
    "U234": 6.160e-06,
    "U235": 6.900e-04,
    "U238": 2.200e-02,
    "O16":  4.540e-02,
}

AIR = {"N14": 4.000e-05, "O16": 1.000e-05}
CLAD = {"Zr": 4.247e-02, "Fe": 1.486e-04, "Cr": 7.598e-05}
WATER = {"H1": 6.664e-02, "O16": 3.332e-02}

PITCH = 1.26


# ------------------------------------------------------------
# CASE COMPOSITION GENERATOR
# ------------------------------------------------------------

def get_case(case_number):
    fuel = dict(BASE_FUEL)

    if 1 <= case_number <= 25:
        name, density = BUC[case_number]

        if case_number == 16:
            # Case I.16 replaces reference U-235 density.
            fuel["U235"] = density
        else:
            fuel[name] = density

        label = name

    elif case_number == 26:
        name, density = B10
        fuel[name] = density
        label = "B10_calibration"

    elif case_number == 27:
        # All 25 BUC nuclides.
        # U-235 is replaced, not added twice.
        for number, (name, density) in BUC.items():
            if number == 16:
                fuel["U235"] = density
            else:
                fuel[name] = density

        label = "All25_BUC"

    else:
        raise ValueError(f"Unsupported case I.{case_number}")

    return label, fuel


# ------------------------------------------------------------
# MATERIAL CREATION
# ------------------------------------------------------------

def make_material(openmc, name, atom_densities, elements=()):
    material = openmc.Material(name=name)

    total_density = sum(atom_densities.values())
    if total_density <= 0:
        raise ValueError(f"Invalid atom density for {name}")

    element_set = set(elements)

    for nuclide, density in atom_densities.items():
        atom_fraction = density / total_density

        if nuclide in element_set:
            material.add_element(
                nuclide, atom_fraction, percent_type="ao"
            )
        else:
            material.add_nuclide(
                nuclide, atom_fraction, percent_type="ao"
            )

    material.set_density("atom/b-cm", total_density)
    material.temperature = 300.0

    return material


# ------------------------------------------------------------
# BUILD AND RUN ONE CASE
# ------------------------------------------------------------

def run_case(case_number, case_dir):

    import openmc

    xs = os.environ.get("OPENMC_CROSS_SECTIONS")

    if not xs or not Path(xs).is_file():
        raise FileNotFoundError(
            "OPENMC_CROSS_SECTIONS is not correctly configured."
        )

    openmc.config["cross_sections"] = xs

    label, fuel_atoms = get_case(case_number)

    fuel = make_material(
        openmc, "OECD reference UO2 fuel", fuel_atoms
    )

    air = make_material(
        openmc, "OECD reference air gap", AIR
    )

    clad = make_material(
        openmc, "OECD reference Zircaloy-4",
        CLAD, elements=("Zr", "Fe", "Cr")
    )

    water = make_material(
        openmc, "OECD reference light water", WATER
    )

    water.add_s_alpha_beta("c_H_in_H2O")

    materials = openmc.Materials([fuel, air, clad, water])

    # ---------------- GEOMETRY ----------------

    fuel_surface = openmc.ZCylinder(r=0.410)
    gap_surface = openmc.ZCylinder(r=0.418)
    clad_surface = openmc.ZCylinder(r=0.475)

    left = openmc.XPlane(
        x0=-PITCH/2, boundary_type="reflective"
    )
    right = openmc.XPlane(
        x0=PITCH/2, boundary_type="reflective"
    )
    bottom = openmc.YPlane(
        y0=-PITCH/2, boundary_type="reflective"
    )
    top = openmc.YPlane(
        y0=PITCH/2, boundary_type="reflective"
    )

    bottom_z = openmc.ZPlane(
        z0=-1.0, boundary_type="reflective"
    )
    top_z = openmc.ZPlane(
        z0=1.0, boundary_type="reflective"
    )

    box = (
        +left & -right &
        +bottom & -top &
        +bottom_z & -top_z
    )

    fuel_cell = openmc.Cell(
        name="Fuel region",
        fill=fuel,
        region=-fuel_surface & box
    )

    gap_cell = openmc.Cell(
        name="Air gap",
        fill=air,
        region=+fuel_surface & -gap_surface & box
    )

    clad_cell = openmc.Cell(
        name="Cladding region",
        fill=clad,
        region=+gap_surface & -clad_surface & box
    )

    moderator_cell = openmc.Cell(
        name="Moderator region",
        fill=water,
        region=+clad_surface & box
    )

    geometry = openmc.Geometry(
        openmc.Universe(
            cells=[
                fuel_cell,
                gap_cell,
                clad_cell,
                moderator_cell
            ]
        )
    )

    # ---------------- SETTINGS ----------------

    settings = openmc.Settings()
    settings.run_mode = "eigenvalue"
    settings.batches = 150
    settings.inactive = 40
    settings.particles = 10000

    settings.temperature = {
        "method": "interpolation",
        "default": 300.0
    }

    entropy_mesh = openmc.RegularMesh()
    entropy_mesh.lower_left = (
        -PITCH/2, -PITCH/2, -1.0
    )
    entropy_mesh.upper_right = (
        PITCH/2, PITCH/2, 1.0
    )
    entropy_mesh.dimension = (10, 10, 1)

    settings.entropy_mesh = entropy_mesh

    settings.source = openmc.IndependentSource(
        space=openmc.stats.Box(
            [-PITCH/2, -PITCH/2, -1.0],
            [PITCH/2, PITCH/2, 1.0]
        ),
        constraints={"fissionable": True}
    )

    # ---------------- TALLIES ----------------

    tallies = openmc.Tallies()

    flux_tally = openmc.Tally(name="total_neutron_flux")
    flux_tally.scores = ["flux"]
    tallies.append(flux_tally)

    tally_nuclides = sorted(
        {"U235", "U238", "O16"} | set(fuel_atoms.keys())
    )

    for nuclide in tally_nuclides:
        tally = openmc.Tally(
            name=f"reaction_rates_{nuclide}"
        )
        tally.nuclides = [nuclide]
        tally.scores = [
            "absorption",
            "nu-fission",
            "scatter"
        ]
        tallies.append(tally)

    model = openmc.Model(
        geometry=geometry,
        materials=materials,
        settings=settings,
        tallies=tallies
    )

    model.export_to_xml()

    print("\n" + "=" * 60, flush=True)
    print(f"STARTING CASE I.{case_number}: {label}", flush=True)
    print(f"Fuel nuclides: {len(fuel_atoms)}", flush=True)
    print(
        f"Fuel total atom density: "
        f"{sum(fuel_atoms.values()):.9e} atoms/barn-cm",
        flush=True
    )
    print("=" * 60, flush=True)

    openmc.run()

    # ---------------- EXTRACT RESULTS ----------------

    statepoint_path = case_dir / "statepoint.150.h5"

    if not statepoint_path.exists():
        raise FileNotFoundError(
            f"Statepoint not found: {statepoint_path}"
        )

    with openmc.StatePoint(str(statepoint_path)) as sp:

        k = float(sp.keff.nominal_value)
        sigma_k = float(sp.keff.std_dev)

        result = {
            "case": case_number,
            "case_id": f"I.{case_number}",
            "label": label,
            "k": k,
            "sigma_k": sigma_k,
            "active_generations": int(sp.n_realizations),
            "final_entropy": float(sp.entropy[-1]),
            "total_neutron_flux": {},
            "reaction_rate_tallies": {},
            "fuel_atom_densities_atoms_per_barn_cm": fuel_atoms,
            "nuclear_data": "ENDF/B-VIII.0"
        }

        flux = sp.get_tally(name="total_neutron_flux")

        result["total_neutron_flux"] = {
            "mean": float(flux.mean.ravel()[0]),
            "std_dev": float(flux.std_dev.ravel()[0])
        }

        for nuclide in tally_nuclides:

            tally = sp.get_tally(
                name=f"reaction_rates_{nuclide}"
            )

            means = tally.mean.ravel()
            stds = tally.std_dev.ravel()

            result["reaction_rate_tallies"][nuclide] = {
                "absorption": {
                    "mean": float(means[0]),
                    "std_dev": float(stds[0])
                },
                "nu-fission": {
                    "mean": float(means[1]),
                    "std_dev": float(stds[1])
                },
                "scatter": {
                    "mean": float(means[2]),
                    "std_dev": float(stds[2])
                }
            }

    # Reactivity change relative to I.0.
    # Negative value means reduced reactivity.
    delta_rho = (1.0/K0 - 1.0/k) * 1.0e5

    # Independent-run uncertainty propagation.
    sigma_delta_rho = math.sqrt(
        (SIGMA_K0 / K0**2)**2 +
        (sigma_k / k**2)**2
    ) * 1.0e5

    result["delta_rho_pcm_vs_I0"] = delta_rho
    result["sigma_delta_rho_pcm_independent"] = sigma_delta_rho

    with open(
        case_dir / "summary.json", "w", encoding="utf-8"
    ) as file:
        json.dump(result, file, indent=2)

    print("\nCASE RESULT", flush=True)
    print(f"Case: I.{case_number} ({label})", flush=True)
    print(f"k = {k:.8f} +/- {sigma_k:.8f}", flush=True)
    print(
        f"Delta rho = {delta_rho:.3f} +/- "
        f"{sigma_delta_rho:.3f} pcm",
        flush=True
    )
    print(f"Saved: {case_dir / 'summary.json'}", flush=True)


# ------------------------------------------------------------
# CONSOLIDATED CSV
# ------------------------------------------------------------

def update_csv(root, output=None):

    rows = []

    for number, (label, k, sigma) in COMPLETED.items():

        delta = (1.0/K0 - 1.0/k) * 1.0e5

        sigma_delta = math.sqrt(
            (SIGMA_K0/K0**2)**2 +
            (sigma/k**2)**2
        ) * 1.0e5

        rows.append({
            "case_id": f"I.{number}",
            "label": label,
            "k": k,
            "sigma_k": sigma,
            "delta_rho_pcm": delta,
            "sigma_delta_rho_pcm": sigma_delta,
            "status": "previously_completed"
        })

    for number in range(3, 28):

        label, _ = get_case(number)
        folder = root / f"case_I{number}_{label}"
        summary_path = folder / "summary.json"

        if not summary_path.exists():
            continue

        with open(summary_path, encoding="utf-8") as file:
            data = json.load(file)

        rows.append({
            "case_id": data["case_id"],
            "label": data["label"],
            "k": data["k"],
            "sigma_k": data["sigma_k"],
            "delta_rho_pcm": data["delta_rho_pcm_vs_I0"],
            "sigma_delta_rho_pcm":
                data["sigma_delta_rho_pcm_independent"],
            "status": "completed"
        })

    rows.sort(
        key=lambda row: int(row["case_id"].split(".")[1])
    )

    output = Path(output) if output else root / "subphase_I_results.csv"
    output.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "case_id",
        "label",
        "k",
        "sigma_k",
        "delta_rho_pcm",
        "sigma_delta_rho_pcm",
        "status"
    ]

    with open(
        output, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(
        f"\nConsolidated CSV updated: {output}",
        flush=True
    )
    print(f"Cases represented: {len(rows)} / 28", flush=True)


# ------------------------------------------------------------
# MAIN DRIVER
# ------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="OECD/NEA Sub-phase I automated case runner"
    )

    parser.add_argument("--start", type=int, default=3)
    parser.add_argument("--end", type=int, default=27)
    parser.add_argument("--rerun", action="store_true",
                        help="re-run cases even if summary.json exists (OVERWRITES outputs; "
                             "use together with a fresh --cases-dir)")
    parser.add_argument("--cases-dir", default=str(Path(__file__).resolve().parents[1] / "cases"),
                        help="directory holding/receiving case_I*_* folders (default: <repo>/cases)")
    parser.add_argument("--results-csv", default=str(Path(__file__).resolve().parents[1] / "work" / "subphase_I_results.csv"),
                        help="legacy runner CSV (default: <repo>/work/subphase_I_results.csv, git-ignored)")
    parser.add_argument("--worker", type=int, help=argparse.SUPPRESS)

    args = parser.parse_args()

    root = Path(args.cases_dir).resolve()

    # Worker mode: one isolated OpenMC process per case.
    if args.worker is not None:
        run_case(args.worker, Path.cwd())  # cwd is the case folder
        return

    if not (3 <= args.start <= args.end <= 27):
        parser.error("Case range must satisfy 3 <= start <= end <= 27.")

    for number in range(args.start, args.end + 1):

        label, _ = get_case(number)

        case_dir = root / f"case_I{number}_{label}"
        case_dir.mkdir(parents=True, exist_ok=True)

        summary_path = case_dir / "summary.json"

        if summary_path.exists() and not args.rerun:
            print(
                f"Skipping I.{number}: existing summary found."
            )
            continue

        print("\n" + "#" * 65)
        print(f"PREPARING CASE I.{number}: {label}")
        print(f"Directory: {case_dir}")
        print("#" * 65, flush=True)

        command = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--worker",
            str(number)
        ]

        process = subprocess.run(
            command,
            cwd=case_dir
        )

        if process.returncode != 0:
            print(
                f"\nSTOPPED: Case I.{number} failed. "
                "Previously completed cases are preserved."
            )
            update_csv(root, args.results_csv)
            sys.exit(process.returncode)

        update_csv(root, args.results_csv)

    update_csv(root, args.results_csv)

    print("\nAll requested cases have been processed.")


if __name__ == "__main__":
    main()
