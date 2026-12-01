import openmc
import h5py
import os
import xml.etree.ElementTree as ET
from pathlib import Path

xml_path = Path(os.environ["OPENMC_CROSS_SECTIONS"])
data_library = openmc.data.DataLibrary.from_xml(str(xml_path))

print("=" * 65)
print("OPENMC NUCLEAR-DATA AUDIT")
print("=" * 65)

print("\n1. CROSS-SECTION LIBRARY")
print("XML:", xml_path)
print("Exists:", xml_path.exists())

print("\n2. MATERIALS USED IN THE OECD MODEL")

materials = openmc.Materials.from_xml(
    Path("materials.xml")
)

for material in materials:
    print(f"\nMaterial: {material.name}")
    print("Temperature:", material.temperature, "K")
    for nuclide in material.nuclides:
        print(
            f"  {nuclide.name}: "
            f"{nuclide.percent:.8g} "
            f"({nuclide.percent_type})"
        )

print("\n3. LIBRARY DATA AVAILABILITY")

root = ET.parse(xml_path).getroot()

entries = {}
for entry in root.findall("library"):
    name = entry.get("materials")
    entries[name] = entry.attrib

for material in materials:
    for nuclide in material.nuclides:
        name = nuclide.name

        if name not in entries:
            print(f"MISSING: {name}")
            continue

        entry = entries[name]
        path = Path(entry["path"])

        print(f"\n{name}")
        print("  File:", path)
        print("  Exists:", path.exists())
        print("  Type:", entry.get("type"))
        print("  Version:", entry.get("version"))

        if path.exists() and path.suffix == ".h5":
            try:
                with h5py.File(path, "r") as h5:
                    print("  HDF5 groups:", list(h5.keys()))

                    if name in h5:
                        group = h5[name]
                        print("  Nuclide groups:", list(group.keys()))

                        if "kTs" in group:
                            print(
                                "  Available temperatures:",
                                list(group["kTs"].keys())
                            )

                        if "urr" in group:
                            print("  Probability-table data: PRESENT")
                        else:
                            print("  Probability-table data: NOT FOUND")

            except Exception as exc:
                print("  HDF5 inspection error:", exc)

print("\n4. ZR-96 SPECIFIC CHECK")

zr96 = entries.get("Zr96")

if zr96:
    path = Path(zr96["path"])
    print("Zr96 file:", path)
    print("Exists:", path.exists())

    if path.exists():
        with h5py.File(path, "r") as h5:
            if "Zr96" in h5:
                group = h5["Zr96"]
                print("Zr96 data groups:", list(group.keys()))

                if "urr" in group:
                    print("URR group contents:", list(group["urr"].keys()))
                else:
                    print("No URR group found.")
else:
    print("Zr96 is not listed in cross_sections.xml")

print("\nAUDIT FINISHED")
