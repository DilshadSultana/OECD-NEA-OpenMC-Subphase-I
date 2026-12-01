import os
from pathlib import Path
import numpy as np
import openmc

# ============================================================
# OECD/NEA PHASE I - CASE I.2
# Tc-99 addition to reference UO2 fuel
# ============================================================

TC99_DENSITY = 5.200e-5

# Case I.0 reference result from the stored reference statepoint (full precision)
K0 = 1.3871866292253618
K0_SD = 0.0007711183474082495

print("=" * 65)
print("OECD/NEA PHASE I - CASE I.2")
print("Tc-99 ADDITION")
print("=" * 65)

# 1. Nuclear data
cross_sections = os.environ.get("OPENMC_CROSS_SECTIONS")

if not cross_sections or not Path(cross_sections).is_file():
    raise FileNotFoundError("Nuclear data XML not configured.")

openmc.config["cross_sections"] = cross_sections

print("OpenMC:", openmc.__version__)
print("Nuclear data:", cross_sections)

# 2. Load Case I.0 model
materials = openmc.Materials.from_xml("materials.xml")
geometry = openmc.Geometry.from_xml("geometry.xml")
settings = openmc.Settings.from_xml("settings.xml")

fuel = next(
    m for m in materials
    if "fuel" in (m.name or "").lower()
)

# 3. Verify original composition
original = fuel.get_nuclide_atom_densities()

required = {"U234", "U235", "U238", "O16"}

if not required.issubset(original):
    raise ValueError(f"Unexpected fuel composition: {original}")

if "Tc99" in original:
    raise ValueError("Tc-99 already present in reference fuel.")

print("\nOriginal fuel composition:")
for name, density in sorted(original.items()):
    print(f"{name:8s}: {density:.9e}")

# 4. Rebuild composition preserving original atom densities
for nuclide in list(original):
    fuel.remove_nuclide(nuclide)

for nuclide, density in original.items():
    fuel.add_nuclide(nuclide, density, "ao")

fuel.add_nuclide("Tc99", TC99_DENSITY, "ao")
fuel.set_density("sum")

# 5. Verify composition
updated = fuel.get_nuclide_atom_densities()

if not np.isclose(updated["Tc99"], TC99_DENSITY, rtol=1e-10):
    raise ValueError("Tc-99 density verification failed.")

for nuclide, density in original.items():
    if not np.isclose(updated[nuclide], density, rtol=1e-10):
        raise ValueError(f"{nuclide} density changed unexpectedly.")

print("\nCase I.2 composition verified.")
print("Tc-99 atom density:", updated["Tc99"])

# 6. Reaction-rate tallies
tallies = openmc.Tallies()

flux = openmc.Tally(name="total_neutron_flux")
flux.filters = [openmc.ParticleFilter(["neutron"])]
flux.scores = ["flux"]
tallies.append(flux)

for nuclide in ["U235", "U238", "O16", "Tc99"]:

    tally = openmc.Tally(name=f"{nuclide}_reaction_rates")
    tally.filters = [
        openmc.ParticleFilter(["neutron"]),
        openmc.MaterialFilter([fuel])
    ]
    tally.nuclides = [nuclide]
    tally.scores = ["absorption", "nu-fission", "scatter"]

    tallies.append(tally)

# 7. Export model
model = openmc.Model(
    geometry=geometry,
    materials=materials,
    settings=settings,
    tallies=tallies
)

model.export_to_xml()

print("\nTally count:", len(tallies))
print("Batches:", settings.batches)
print("Inactive batches:", settings.inactive)
print("Particles:", settings.particles)

# 8. Run
print("\nStarting Case I.2 simulation...\n")
openmc.run()

# 9. Extract results
statepoint = f"statepoint.{settings.batches}.h5"

if not Path(statepoint).exists():
    raise FileNotFoundError("Statepoint not generated.")

results_dir = Path("results")
results_dir.mkdir(exist_ok=True)

with openmc.StatePoint(statepoint) as sp:

    k2 = float(sp.keff.nominal_value)
    k2_sd = float(sp.keff.std_dev)

    # Correct sign: perturbed minus reference reactivity
    delta_rho = (1.0 / K0) - (1.0 / k2)

    delta_rho_sd = np.sqrt(
        (K0_SD / K0**2)**2 +
        (k2_sd / k2**2)**2
    )

    print("\n" + "=" * 65)
    print("CASE I.2 RESULTS")
    print("=" * 65)

    print(f"Case I.0 k: {K0:.6f} +/- {K0_SD:.6f}")
    print(f"Case I.2 k: {k2:.6f} +/- {k2_sd:.6f}")
    print(
        f"Reactivity change: {delta_rho*1e5:.3f} "
        f"+/- {delta_rho_sd*1e5:.3f} pcm"
    )

    with open(results_dir / "case_I2_summary.txt", "w") as report:

        report.write("OECD/NEA PHASE I - CASE I.2\n")
        report.write("Tc-99 addition\n\n")
        report.write(f"Mo/Tc nuclide density: {TC99_DENSITY:.9e}\n")
        report.write(f"Case I.0 k: {K0:.6f} +/- {K0_SD:.6f}\n")
        report.write(f"Case I.2 k: {k2:.6f} +/- {k2_sd:.6f}\n")
        report.write(
            f"Reactivity change: {delta_rho*1e5:.6f} "
            f"+/- {delta_rho_sd*1e5:.6f} pcm\n\n"
        )

        for tally in sp.tallies.values():

            means = np.asarray(tally.mean).flatten()
            stds = np.asarray(tally.std_dev).flatten()

            print(f"\n{tally.name}")

            for i, score in enumerate(tally.scores):
                print(
                    f"{score:15s}: "
                    f"{means[i]:.9e} +/- {stds[i]:.9e}"
                )

                report.write(
                    f"{tally.name} | {score}: "
                    f"{means[i]:.9e} +/- {stds[i]:.9e}\n"
                )

print("\nCASE I.2 SIMULATION COMPLETED")
print("Results:", results_dir.resolve())
