import os
from pathlib import Path
import numpy as np
import openmc

# ============================================================
# OECD/NEA SMALL-SAMPLE REACTIVITY BENCHMARK
# SUB-PHASE I - CASE I.1
# Addition of Mo-95
# ============================================================

MO95_DENSITY = 5.300e-5

# Case I.0 result from the stored reference statepoint (full precision)
K0 = 1.3871866292253618
K0_SD = 0.0007711183474082495

print("=" * 65)
print("OECD/NEA SUB-PHASE I - CASE I.1")
print("Mo-95 ADDITION")
print("=" * 65)

# ------------------------------------------------------------
# 1. Nuclear data
# ------------------------------------------------------------

cross_sections = os.environ.get("OPENMC_CROSS_SECTIONS")

if not cross_sections or not Path(cross_sections).is_file():
    raise FileNotFoundError("OPENMC_CROSS_SECTIONS is not configured.")

openmc.config["cross_sections"] = cross_sections

print("OpenMC version:", openmc.__version__)
print("Nuclear data:", cross_sections)

# ------------------------------------------------------------
# 2. Load Case I.0 model inputs
# ------------------------------------------------------------

materials = openmc.Materials.from_xml("materials.xml")
geometry = openmc.Geometry.from_xml("geometry.xml")
settings = openmc.Settings.from_xml("settings.xml")

fuel = next(
    material for material in materials
    if "fuel" in (material.name or "").lower()
)

# ------------------------------------------------------------
# 3. Record original fuel atom densities
# ------------------------------------------------------------

original_densities = fuel.get_nuclide_atom_densities()

required = {"U234", "U235", "U238", "O16"}

if not required.issubset(original_densities):
    raise ValueError(
        f"Unexpected Case I.0 fuel composition: {original_densities}"
    )

if "Mo95" in original_densities:
    raise ValueError("Mo-95 already exists. Refusing to add it twice.")

print("\nOriginal Case I.0 fuel atom densities:")

for nuclide, density in sorted(original_densities.items()):
    print(f"{nuclide:8s}: {density:.9e}")

# ------------------------------------------------------------
# 4. Add Mo-95 at the benchmark-specified atom density
#
# Rebuild the composition using absolute atom densities.
# This preserves every original nuclide density.
# ------------------------------------------------------------

for nuclide in list(original_densities):
    fuel.remove_nuclide(nuclide)

for nuclide, density in original_densities.items():
    fuel.add_nuclide(nuclide, density, "ao")

fuel.add_nuclide("Mo95", MO95_DENSITY, "ao")
fuel.set_density("sum")

# ------------------------------------------------------------
# 5. Verify the perturbed composition
# ------------------------------------------------------------

new_densities = fuel.get_nuclide_atom_densities()

print("\nCase I.1 fuel atom densities:")

for nuclide, density in sorted(new_densities.items()):
    print(f"{nuclide:8s}: {density:.9e}")

if not np.isclose(
    new_densities["Mo95"],
    MO95_DENSITY,
    rtol=1e-10
):
    raise ValueError("Mo-95 density does not match benchmark.")

for nuclide, original_density in original_densities.items():
    if not np.isclose(
        new_densities[nuclide],
        original_density,
        rtol=1e-10
    ):
        raise ValueError(
            f"Original density changed for {nuclide}."
        )

print("\nMaterial verification: PASSED")
print("Mo-95 density:", new_densities["Mo95"])
print(
    "Original total atom density:",
    sum(original_densities.values())
)
print(
    "New total atom density:",
    sum(new_densities.values())
)

# ------------------------------------------------------------
# 6. Define benchmark reaction-rate tallies
#
# Flux: total neutron flux
# Absorption: absorption reaction rate
# Production: neutron production by fission (nu-fission)
# Scattering: scattering reaction rate
# ------------------------------------------------------------

tallies = openmc.Tallies()

flux = openmc.Tally(name="total_neutron_flux")
flux.filters = [openmc.ParticleFilter(["neutron"])]
flux.scores = ["flux"]
tallies.append(flux)

nuclides_to_tally = ["U235", "U238", "O16", "Mo95"]

for nuclide in nuclides_to_tally:

    tally = openmc.Tally(
        name=f"{nuclide}_reaction_rates"
    )

    tally.filters = [
        openmc.ParticleFilter(["neutron"]),
        openmc.MaterialFilter([fuel])
    ]

    tally.nuclides = [nuclide]

    tally.scores = [
        "absorption",
        "nu-fission",
        "scatter"
    ]

    tallies.append(tally)

# ------------------------------------------------------------
# 7. Export independent Case I.1 model
# ------------------------------------------------------------

model = openmc.Model(
    geometry=geometry,
    materials=materials,
    settings=settings,
    tallies=tallies
)

model.export_to_xml()

print("\nModel exported.")
print("Number of tallies:", len(tallies))
print("Batches:", settings.batches)
print("Inactive batches:", settings.inactive)
print("Particles per batch:", settings.particles)

# ------------------------------------------------------------
# 8. Run simulation
# ------------------------------------------------------------

print("\nStarting Case I.1 simulation...\n")

openmc.run()

# ------------------------------------------------------------
# 9. Extract results
# ------------------------------------------------------------

statepoint = f"statepoint.{settings.batches}.h5"

if not Path(statepoint).exists():
    raise FileNotFoundError("Case I.1 statepoint not generated.")

results_dir = Path("results")
results_dir.mkdir(exist_ok=True)

with openmc.StatePoint(statepoint) as sp:

    k1 = float(sp.keff.nominal_value)
    k1_sd = float(sp.keff.std_dev)

    # Reactivity change relative to Case I.0
    delta_rho = (1.0 / K0) - (1.0 / k1)

    delta_rho_sd = np.sqrt(
        (k1_sd / k1**2)**2 +
        (K0_SD / K0**2)**2
    )

    print("\n" + "=" * 65)
    print("CASE I.1 RESULTS")
    print("=" * 65)

    print(f"Case I.0 k-effective: {K0:.6f} +/- {K0_SD:.6f}")
    print(f"Case I.1 k-effective: {k1:.6f} +/- {k1_sd:.6f}")

    print(
        f"Reactivity change: {delta_rho * 1e5:.3f} "
        f"+/- {delta_rho_sd * 1e5:.3f} pcm"
    )

    with open(
        results_dir / "case_I1_summary.txt",
        "w"
    ) as report:

        report.write("OECD/NEA SUB-PHASE I - CASE I.1\n")
        report.write("Mo-95 addition\n\n")

        report.write(f"OpenMC version: {openmc.__version__}\n")
        report.write(f"Mo-95 density: {MO95_DENSITY:.9e} atom/b-cm\n")
        report.write(f"Case I.0 k: {K0:.6f} +/- {K0_SD:.6f}\n")
        report.write(f"Case I.1 k: {k1:.6f} +/- {k1_sd:.6f}\n")
        report.write(
            f"Reactivity change: {delta_rho * 1e5:.6f} "
            f"+/- {delta_rho_sd * 1e5:.6f} pcm\n\n"
        )

        report.write("REACTION-RATE TALLIES\n")

        for tally in sp.tallies.values():

            mean = np.asarray(tally.mean).flatten()
            std = np.asarray(tally.std_dev).flatten()

            print(f"\n{tally.name}")

            for i, score in enumerate(tally.scores):
                print(
                    f"{score:15s}: "
                    f"{mean[i]:.9e} +/- {std[i]:.9e}"
                )

                report.write(
                    f"{tally.name} | {score}: "
                    f"{mean[i]:.9e} +/- {std[i]:.9e}\n"
                )

print("\n" + "=" * 65)
print("CASE I.1 SIMULATION COMPLETED")
print("Results directory:", results_dir.resolve())
print("=" * 65)
