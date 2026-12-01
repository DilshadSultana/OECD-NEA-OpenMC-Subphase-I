import h5py
import numpy as np
import os
from pathlib import Path

xml = Path(os.environ["OPENMC_CROSS_SECTIONS"]).resolve()
zr_file = xml.parent / "neutron" / "Zr96.h5"

columns = [
    "Cumulative probability",
    "Total cross section",
    "Elastic cross section",
    "Fission cross section",
    "Capture cross section",
    "Heating number"
]

print("=" * 70)
print("Zr-96 URR NEGATIVE-ENTRY DIAGNOSTIC")
print("=" * 70)
print("File:", zr_file)
print("Exists:", zr_file.exists())

with h5py.File(zr_file, "r") as h5:
    urr = h5["Zr96"]["urr"]

    print("\nURR metadata:")
    for key, value in urr.attrs.items():
        print(f"  {key}: {value}")

    for temperature in ["294K", "600K"]:
        print("\n" + "=" * 70)
        print("TEMPERATURE:", temperature)

        group = urr[temperature]
        energy = group["energy"][()]
        table = group["table"][()]

        print("Table shape:", table.shape)
        print("Energy range (eV):", energy.min(), "to", energy.max())

        indices = np.argwhere(table < 0)

        print("Total negative entries:", len(indices))

        if len(indices) == 0:
            print("No negative entries.")
            continue

        for energy_index, column_index, band_index in indices:
            print("\nNegative entry:")
            print("  Energy index:", energy_index)
            print("  Energy (eV):", energy[energy_index])
            print("  Column:", column_index, "-", columns[column_index])
            print("  Band:", band_index)
            print("  Value:", table[energy_index, column_index, band_index])

            print("  Full row for this column:")
            print(table[energy_index, column_index, :])

        print("\nNegative-entry count by column:")
        for j, name in enumerate(columns):
            count = int(np.count_nonzero(table[:, j, :] < 0))
            print(f"  {j} - {name}: {count}")

print("\nDIAGNOSTIC COMPLETE")
