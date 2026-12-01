import os
from pathlib import Path

import openmc
import numpy as np

print("=" * 65)
print("OECD/NEA PHASE I - CASE I.0")
print("REACTION-RATE TALLY SIMULATION")
print("=" * 65)

# ============================================================
# 1. ENVIRONMENT
# ============================================================

cross_sections = os.environ.get("OPENMC_CROSS_SECTIONS")

if not cross_sections or not Path(cross_sections).is_file():
    raise FileNotFoundError("Nuclear data XML is unavailable.")

openmc.config["cross_sections"] = cross_sections

print("OpenMC:", openmc.__version__)
print("Nuclear data:", cross_sections)

# ============================================================
# 2. LOAD EXISTING BENCHMARK MODEL
# ============================================================

materials = openmc.Materials.from_xml("materials.xml")
geometry = openmc.Geometry.from_xml("geometry.xml")
settings = openmc.Settings.from_xml("settings.xml")

fuel = next(
    m for m in materials
    if "fuel" in (m.name or "").lower()
)

fuel_nuclides = {n.name for n in fuel.nuclides}

for name in ["U235", "U238"]:
    if name not in fuel_nuclides:
        raise ValueError(f"{name} missing from fuel.")

print("\nFuel:", fuel.name)
print("Fuel nuclides:", sorted(fuel_nuclides))

# ============================================================
# 3. TALLY COLLECTION
# ============================================================

tallies = openmc.Tallies()

# ------------------------------------------------------------
# 3A. TOTAL NEUTRON FLUX
# ------------------------------------------------------------

flux = openmc.Tally(name="total_neutron_flux")
flux.filters = [
    openmc.ParticleFilter(["neutron"])
]
flux.scores = ["flux"]

tallies.append(flux)

# ------------------------------------------------------------
# 3B. GLOBAL FUEL REACTION RATES
# ------------------------------------------------------------

for nuclide in ["U235", "U238"]:

    for reaction in ["absorption", "fission", "nu-fission"]:

        tally = openmc.Tally(
            name=f"{nuclide}_{reaction}"
        )

        tally.filters = [
            openmc.ParticleFilter(["neutron"]),
            openmc.MaterialFilter([fuel]),
        ]

        # Nuclide selection belongs here, not in a filter.
        tally.nuclides = [nuclide]
        tally.scores = [reaction]

        tallies.append(tally)

# ============================================================
# 4. SPATIAL MESH
# ============================================================

mesh = openmc.RegularMesh()
mesh.dimension = (20, 20, 1)
mesh.lower_left = (-0.63, -0.63, -1.0)
mesh.upper_right = (0.63, 0.63, 1.0)

mesh_filter = openmc.MeshFilter(mesh)

# ------------------------------------------------------------
# 4A. SPATIAL TOTAL FLUX
# ------------------------------------------------------------

spatial_flux = openmc.Tally(name="spatial_flux")
spatial_flux.filters = [
    openmc.ParticleFilter(["neutron"]),
    mesh_filter,
]
spatial_flux.scores = ["flux"]

tallies.append(spatial_flux)

# ------------------------------------------------------------
# 4B. SPATIAL FUEL REACTION RATES
# ------------------------------------------------------------

for nuclide in ["U235", "U238"]:

    for reaction in ["absorption", "fission"]:

        tally = openmc.Tally(
            name=f"spatial_{nuclide}_{reaction}"
        )

        tally.filters = [
            openmc.ParticleFilter(["neutron"]),
            openmc.MaterialFilter([fuel]),
            mesh_filter,
        ]

        tally.nuclides = [nuclide]
        tally.scores = [reaction]

        tallies.append(tally)

# ============================================================
# 5. EXPORT
# ============================================================

model = openmc.Model(
    geometry=geometry,
    materials=materials,
    settings=settings,
    tallies=tallies,
)

model.export_to_xml()

print("\nTally definitions:", len(tallies))
print("Mesh dimensions:", mesh.dimension)
print("Batches:", settings.batches)
print("Inactive batches:", settings.inactive)
print("Particles:", settings.particles)

# ============================================================
# 6. RUN SIMULATION
# ============================================================

print("\nStarting OpenMC simulation...\n")

openmc.run()

# ============================================================
# 7. EXTRACT AND SAVE RESULTS
# ============================================================

statepoint_file = f"statepoint.{settings.batches}.h5"

if not Path(statepoint_file).exists():
    raise FileNotFoundError(
        f"Statepoint not generated: {statepoint_file}"
    )

output = Path("results")
output.mkdir(exist_ok=True)

with openmc.StatePoint(statepoint_file) as sp:

    print("\n" + "=" * 65)
    print("SIMULATION RESULTS")
    print("=" * 65)

    print("\nCombined k-effective:")
    print(sp.keff)

    with open(output / "tally_summary.txt", "w") as report:

        report.write("OECD/NEA PHASE I - CASE I.0\n")
        report.write("REACTION-RATE TALLY RESULTS\n\n")
        report.write(f"OpenMC version: {openmc.__version__}\n")
        report.write(f"Combined k-effective: {sp.keff}\n\n")

        for tally in sp.tallies.values():

            mean = np.asarray(tally.mean)
            std = np.asarray(tally.std_dev)

            print(f"\n{tally.name}")
            print("Mean shape:", mean.shape)
            print("Mean values:", mean.flatten()[:10])
            print("Standard deviations:", std.flatten()[:10])

            report.write(f"\nTally: {tally.name}\n")
            report.write(f"Mean: {mean.flatten()}\n")
            report.write(f"Standard deviation: {std.flatten()}\n")

print("\n" + "=" * 65)
print("TALLY SIMULATION COMPLETED")
print("Results:", output.resolve())
print("=" * 65)
