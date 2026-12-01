import os
import h5py
import openmc
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

xml_path = Path(os.environ["OPENMC_CROSS_SECTIONS"]).resolve()
xml_root = ET.parse(xml_path).getroot()

print("=" * 70)
print("CORRECTED OPENMC NUCLEAR-DATA AUDIT")
print("=" * 70)

print("\n1. CROSS-SECTION LIBRARY")
print("XML:", xml_path)
print("XML exists:", xml_path.exists())
print("XML directory:", xml_path.parent)

# Load OpenMC's library metadata
library = openmc.data.DataLibrary.from_xml(str(xml_path))

# Resolve XML paths relative to the XML file's directory
entries = {}

for entry in xml_root.findall("library"):
    name = entry.get("materials")
    raw_path = Path(entry.get("path"))

    if raw_path.is_absolute():
        resolved_path = raw_path
    else:
        resolved_path = (xml_path.parent / raw_path).resolve()

    entries[name] = {
        "path": resolved_path,
        "type": entry.get("type"),
        "version": entry.get("version"),
    }

print("\n2. MATERIALS USED IN THE OECD MODEL")

materials = openmc.Materials.from_xml("materials.xml")

used_nuclides = set()

for material in materials:
    print(f"\nMaterial: {material.name}")
    print("Temperature:", material.temperature, "K")

    for nuclide in material.nuclides:
        name = nuclide.name
        used_nuclides.add(name)

        print(
            f"  {name}: {nuclide.percent:.9g} "
            f"({nuclide.percent_type})"
        )

print("\n3. NUCLEAR DATA FILE VERIFICATION")

missing = []
available = []

for name in sorted(used_nuclides):
    print(f"\n{name}")

    if name not in entries:
        print("  STATUS: NOT LISTED IN XML")
        missing.append(name)
        continue

    info = entries[name]
    path = info["path"]

    print("  XML path:", path)
    print("  File exists:", path.exists())
    print("  Type:", info["type"])

    if not path.exists():
        print("  STATUS: FILE MISSING")
        missing.append(name)
        continue

    print("  STATUS: AVAILABLE")
    available.append(name)

    if path.suffix == ".h5":
        try:
            with h5py.File(path, "r") as h5:
                print("  HDF5 top-level groups:", list(h5.keys()))

                if name in h5:
                    group = h5[name]
                    print("  Nuclide data groups:", list(group.keys()))

                    if "kTs" in group:
                        print(
                            "  Available temperatures:",
                            list(group["kTs"].keys())
                        )

                    print(
                        "  URR probability-table data:",
                        "PRESENT" if "urr" in group else "NOT FOUND"
                    )

        except Exception as exc:
            print("  HDF5 inspection error:", repr(exc))

print("\n4. ZR-96 PROBABILITY-TABLE INVESTIGATION")

if "Zr96" not in entries:
    print("Zr96 is not listed in the XML.")

else:
    path = entries["Zr96"]["path"]
    print("Zr96 file:", path)
    print("File exists:", path.exists())

    if path.exists():
        with h5py.File(path, "r") as h5:
            if "Zr96" not in h5:
                print("No Zr96 group found inside the HDF5 file.")
            else:
                group = h5["Zr96"]

                print("Zr96 groups:", list(group.keys()))

                if "urr" not in group:
                    print("No URR group found.")
                else:
                    urr = group["urr"]
                    print("\nURR group contents:")

                    def inspect_dataset(name, obj):
                        if isinstance(obj, h5py.Dataset):
                            print(
                                f"\n  Dataset: {name}\n"
                                f"  Shape: {obj.shape}\n"
                                f"  Data type: {obj.dtype}"
                            )

                            if obj.size > 0 and obj.dtype.kind in "fi":
                                data = obj[()]
                                finite = data[np.isfinite(data)]

                                if finite.size:
                                    print("  Minimum:", float(finite.min()))
                                    print("  Maximum:", float(finite.max()))
                                    print(
                                        "  Negative values:",
                                        int(np.count_nonzero(finite < 0))
                                    )

                    urr.visititems(inspect_dataset)

print("\n5. AUDIT SUMMARY")
print("Nuclides required:", len(used_nuclides))
print("Files available:", len(available))
print("Files missing:", len(missing))

if missing:
    print("Missing nuclides:", sorted(missing))
else:
    print("All material nuclides have existing library files.")

print("\nAUDIT COMPLETE")
