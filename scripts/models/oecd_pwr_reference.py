import openmc

# ==========================================================
# OECD/NEA PHASE I - PWR SINGLE PIN-CELL REFERENCE MODEL
# Source: Leconte and Santamarina, December 2010, Sections 2.1 and 3.1
# Nuclear data: ENDF/B-VIII.0 (not the benchmark's recommended libraries)
# ==========================================================

# ----------------------------------------------------------
# 1. MATERIALS: ATOMIC DENSITIES FROM THE BENCHMARK
# Units: atoms/barn-cm
# ----------------------------------------------------------

# UO2 fuel
fuel = openmc.Material(name="OECD reference UO2 fuel")

fuel_atoms = {
    "U234": 6.160e-6,
    "U235": 6.900e-4,
    "U238": 2.200e-2,
    "O16":  4.540e-2
}

fuel_total = sum(fuel_atoms.values())

for nuclide, density in fuel_atoms.items():
    fuel.add_nuclide(
        nuclide,
        density / fuel_total,
        percent_type="ao"
    )

fuel.set_density("atom/b-cm", fuel_total)
fuel.temperature = 300.0


# Air-filled fuel-cladding gap
air = openmc.Material(name="OECD reference air gap")

air_atoms = {
    "N14": 4.000e-5,
    "O16": 1.000e-5
}

air_total = sum(air_atoms.values())

for nuclide, density in air_atoms.items():
    air.add_nuclide(
        nuclide,
        density / air_total,
        percent_type="ao"
    )

air.set_density("atom/b-cm", air_total)
air.temperature = 300.0


# Zircaloy-4 cladding
clad = openmc.Material(name="OECD reference Zircaloy-4")

clad_atoms = {
    "Zr": 4.247e-2,
    "Fe": 1.486e-4,
    "Cr": 7.598e-5
}

clad_total = sum(clad_atoms.values())

for element, density in clad_atoms.items():
    clad.add_element(
        element,
        density / clad_total,
        percent_type="ao"
    )

clad.set_density("atom/b-cm", clad_total)
clad.temperature = 300.0


# Light water moderator
water = openmc.Material(name="OECD reference light water")

water_atoms = {
    "H1": 6.664e-2,
    "O16": 3.332e-2
}

water_total = sum(water_atoms.values())

for nuclide, density in water_atoms.items():
    water.add_nuclide(
        nuclide,
        density / water_total,
        percent_type="ao"
    )

water.set_density("atom/b-cm", water_total)
water.add_s_alpha_beta("c_H_in_H2O")
water.temperature = 300.0


materials = openmc.Materials([fuel, air, clad, water])
materials.export_to_xml()


# ----------------------------------------------------------
# 2. GEOMETRY
# ----------------------------------------------------------

fuel_radius = 0.410
clad_inner_radius = 0.418
clad_outer_radius = 0.475
pitch = 1.26

fuel_surface = openmc.ZCylinder(r=fuel_radius)
gap_surface = openmc.ZCylinder(r=clad_inner_radius)
clad_surface = openmc.ZCylinder(r=clad_outer_radius)

left = openmc.XPlane(
    x0=-pitch/2, boundary_type="reflective"
)
right = openmc.XPlane(
    x0=pitch/2, boundary_type="reflective"
)
bottom = openmc.YPlane(
    y0=-pitch/2, boundary_type="reflective"
)
top = openmc.YPlane(
    y0=pitch/2, boundary_type="reflective"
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

root = openmc.Universe(
    cells=[fuel_cell, gap_cell, clad_cell, moderator_cell]
)

geometry = openmc.Geometry(root)
geometry.export_to_xml()


# ----------------------------------------------------------
# 3. SIMULATION SETTINGS
# ----------------------------------------------------------

settings = openmc.Settings()
settings.run_mode = "eigenvalue"

settings.batches = 150
settings.inactive = 40
settings.particles = 10000

settings.temperature = {
    "method": "interpolation",
    "default": 300.0
}

# Entropy mesh
entropy_mesh = openmc.RegularMesh()
entropy_mesh.lower_left = (-pitch/2, -pitch/2, -1.0)
entropy_mesh.upper_right = (pitch/2, pitch/2, 1.0)
entropy_mesh.dimension = (10, 10, 1)

settings.entropy_mesh = entropy_mesh

settings.source = openmc.IndependentSource(
    space=openmc.stats.Box(
        [-pitch/2, -pitch/2, -1.0],
        [pitch/2, pitch/2, 1.0]
    ),
    constraints={"fissionable": True}
)

settings.export_to_xml()


# ----------------------------------------------------------
# 4. GEOMETRY PLOT
# ----------------------------------------------------------

plot = openmc.Plot()
plot.filename = "oecd_reference_geometry"
plot.width = (pitch, pitch)
plot.pixels = (800, 800)
plot.basis = "xy"
plot.origin = (0.0, 0.0, 0.0)
plot.color_by = "material"

plot.colors = {
    fuel: "orange",
    air: "white",
    clad: "gray",
    water: "lightblue"
}

openmc.Plots([plot]).export_to_xml()


# ----------------------------------------------------------
# 5. RUN
# ----------------------------------------------------------

print("Starting OECD/NEA Phase I reference-condition model...")
print("Fuel atomic density:", fuel_total)
print("Air atomic density:", air_total)
print("Cladding atomic density:", clad_total)
print("Moderator atomic density:", water_total)

openmc.run()


# ----------------------------------------------------------
# 6. RESULTS
# ----------------------------------------------------------

with openmc.StatePoint("statepoint.150.h5") as sp:
    print("\nOECD reference-condition simulation completed.")
    print("Combined multiplication factor:", sp.keff)
    print("Active generations:", sp.n_realizations)
    print("Final source entropy:", sp.entropy[-1])

openmc.plot_geometry()

print("\nReference geometry plot generated.")
