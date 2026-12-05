
import pandas as pd
import numpy as np

# ==========================================
# NEGATIVE HEAT INVESTIGATION
# GAIA HP 601300 - LFP
# ==========================================

# 1. Load calculated heat-generation data
df = pd.read_csv("gaia_lfp_total_heat_generation.csv")

# 2. Select 1C data
data_1C = df[df["C_rate"] == "1C"].copy()

# 3. Find the point with minimum total heat
minimum_index = data_1C["Total_heat_W"].idxmin()
minimum_point = data_1C.loc[minimum_index]

target_DOD = minimum_point["DOD"]

print("\n========== NEGATIVE HEAT INVESTIGATION ==========")

print(f"\nMinimum total heat occurs at {target_DOD:.2f}% DOD")

# 4. Display individual heat contributions
print("\n========== HEAT COMPONENTS AT MINIMUM ==========")

components = {
    "Reaction heat": minimum_point["Reaction_W"],
    "Ohmic heat": minimum_point["Ohmic_W"],
    "Reversible heat": minimum_point["Reversible_W"],
    "Total heat": minimum_point["Total_heat_W"]
}

for name, value in components.items():
    print(f"{name}: {value:.4f} W")

# 5. Examine nearby DOD values
print("\n========== NEARBY DOD VALUES ==========")

nearby = data_1C[
    (data_1C["DOD"] >= target_DOD - 3) &
    (data_1C["DOD"] <= target_DOD + 3)
]

print(
    nearby[
        [
            "DOD",
            "Reaction_W",
            "Ohmic_W",
            "Reversible_W",
            "Total_heat_W"
        ]
    ].to_string(index=False)
)

# 6. Check whether reversible heat offsets
# the other two heat components
non_reversible_heat = (
    minimum_point["Reaction_W"] +
    minimum_point["Ohmic_W"]
)

print("\n========== PHYSICAL INTERPRETATION CHECK ==========")

print(f"Reaction + ohmic heat: {non_reversible_heat:.4f} W")
print(f"Reversible heat: {minimum_point['Reversible_W']:.4f} W")

if minimum_point["Total_heat_W"] < 0:
    print("Total heat is negative at this DOD.")
else:
    print("Total heat is positive at this DOD.")

if minimum_point["Reversible_W"] < 0:
    print("Reversible heat acts as a cooling contribution here.")
else:
    print("Reversible heat acts as a heating contribution here.")

print("\nINVESTIGATION COMPLETED.")
