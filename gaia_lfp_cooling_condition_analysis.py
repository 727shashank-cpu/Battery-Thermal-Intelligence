import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from gaia_lfp_experimental_data import (
    time_1C, temp_1C,
    time_3C, temp_3C,
    time_5C, temp_5C
)


# ==========================================
# 1. BATTERY PARAMETERS
# ==========================================

capacity_Ah = 18.0

ambient_temperature = 25.0
initial_core_temperature = 26.0
initial_surface_temperature = 26.0

core_thermal_capacitance = 1079.3
surface_thermal_capacitance = 25.90

core_surface_resistance = 0.92

dt = 1.0

surface_area = 0.030159


# ==========================================
# 2. COOLING CONDITIONS
# ==========================================

cooling_conditions = {
    "Weak natural convection": 2.0,
    "Natural convection": 4.1,
    "Enhanced cooling": 8.0,
    "Moderate forced cooling": 15.0,
    "Strong forced cooling": 30.0
}

print("COOLING CONDITION ANALYSIS")
print("--------------------------")

for condition, h in cooling_conditions.items():

    Ru = 1 / (h * surface_area)

    print(
        f"{condition}: "
        f"h = {h:.1f} W/m²K, "
        f"Ru = {Ru:.4f} K/W"
    )

# ==========================================
# 3. EXPERIMENTAL DATA COLLECTION
# ==========================================

experimental_data = {
    "1C": (time_1C, temp_1C),
    "3C": (time_3C, temp_3C),
    "5C": (time_5C, temp_5C)
}

heat_data = pd.read_csv(
    "gaia_lfp_total_heat_generation.csv"
)

print("\nExperimental datasets loaded.")
print("Heat-generation dataset loaded.")

# ==========================================
# 4. TWO-NODE THERMAL SIMULATION FUNCTION
# ==========================================

def run_simulation(C_rate, h):

    current = C_rate * capacity_Ah

    Ru = 1 / (h * surface_area)

    # Select heat-generation data
    rate_label = f"{int(C_rate)}C"

    rate_data = heat_data[
        heat_data["C_rate"] == rate_label
    ].copy()

    rate_data = rate_data.sort_values("DOD")

    dod_data = rate_data["DOD"].to_numpy()
    heat_data_W = rate_data["Total_heat_W"].to_numpy()

    # Calculate simulation time
    initial_DOD = dod_data.min()
    final_DOD = dod_data.max()

    total_time = (
        (final_DOD - initial_DOD) / 100
        * capacity_Ah * 3600 / current
    )

    time = np.arange(0, total_time + dt, dt)

    # Calculate DOD at every time step
    DOD = initial_DOD + (
        current * time / (capacity_Ah * 3600)
    ) * 100

    DOD = np.clip(DOD, initial_DOD, final_DOD)

    # Interpolate heat generation
    heat_generation = np.interp(
        DOD,
        dod_data,
        heat_data_W
    )

    # Initialise temperatures
    core_temperature = np.zeros(len(time))
    surface_temperature = np.zeros(len(time))

    core_temperature[0] = initial_core_temperature
    surface_temperature[0] = initial_surface_temperature

    # Euler numerical solution
    for i in range(len(time) - 1):

        heat_core_to_surface = (
            core_temperature[i] - surface_temperature[i]
        ) / core_surface_resistance

        heat_surface_to_ambient = (
            surface_temperature[i] - ambient_temperature
        ) / Ru

        dTc_dt = (
            heat_generation[i] - heat_core_to_surface
        ) / core_thermal_capacitance

        dTs_dt = (
            heat_core_to_surface - heat_surface_to_ambient
        ) / surface_thermal_capacitance

        core_temperature[i + 1] = (
            core_temperature[i] + dTc_dt * dt
        )

        surface_temperature[i + 1] = (
            surface_temperature[i] + dTs_dt * dt
        )

    return (
        time,
        core_temperature,
        surface_temperature,
        Ru
    )

# ==========================================
# 5. TEST ONE SIMULATION
# ==========================================

time, core_temperature, surface_temperature, Ru = run_simulation(
    C_rate=1.0,
    h=4.1
)

print("\n========== TEST SIMULATION ==========")

print(f"Cooling coefficient: 4.1 W/m²K")
print(f"Thermal resistance: {Ru:.4f} K/W")

print(
    f"Maximum core temperature: "
    f"{core_temperature.max():.4f} °C"
)

print(
    f"Maximum surface temperature: "
    f"{surface_temperature.max():.4f} °C"
)

print(f"Simulation duration: {time[-1]:.2f} seconds")


# ==========================================
# 6. RUN ALL COOLING SIMULATIONS
# ==========================================

results = {}

for rate in [1.0, 3.0, 5.0]:

    rate_label = f"{int(rate)}C"

    results[rate_label] = {}

    for condition, h in cooling_conditions.items():

        time, core_temp, surface_temp, Ru = run_simulation(
            C_rate=rate,
            h=h
        )

        results[rate_label][condition] = {
            "time": time,
            "core_temperature": core_temp,
            "surface_temperature": surface_temp,
            "Ru": Ru
        }

        print(
            f"{rate_label} | {condition} | "
            f"Core max: {core_temp.max():.4f} °C | "
            f"Surface max: {surface_temp.max():.4f} °C"
        )



# ==========================================
# 7. VALIDATION OF ALL COOLING CONDITIONS
# ==========================================

validation_results = []

for rate_label, rate_results in results.items():

    experimental_time, experimental_temperature = (
        experimental_data[rate_label]
    )

    for condition, simulation in rate_results.items():

        time = simulation["time"]
        surface_temp = simulation["surface_temperature"]

        # Select overlapping experimental timestamps
        overlap = (
            (experimental_time >= time[0]) &
            (experimental_time <= time[-1])
        )

        comparison_time = experimental_time[overlap]
        comparison_experimental = experimental_temperature[overlap]

        predicted_temperature = np.interp(
            comparison_time,
            time,
            surface_temp
        )

        errors = predicted_temperature - comparison_experimental

        mae = np.mean(np.abs(errors))
        rmse = np.sqrt(np.mean(errors**2))
        bias = np.mean(errors)

        validation_results.append({
            "C_rate": rate_label,
            "Cooling condition": condition,
            "MAE_C": mae,
            "RMSE_C": rmse,
            "Bias_C": bias,
            "Compared points": len(comparison_time)
        })


# Convert results into a DataFrame
validation_df = pd.DataFrame(validation_results)

print("\n========== COOLING VALIDATION RESULTS ==========")

print(
    validation_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
)


# ==========================================
# 8. SAVE VALIDATION RESULTS
# ==========================================

validation_df["h_W_m2K"] = (
    validation_df["Cooling condition"].map(cooling_conditions)
)

validation_df.to_csv(
    "gaia_lfp_cooling_validation.csv",
    index=False
)


# ==========================================
# 9. RMSE COMPARISON
# ==========================================

plt.figure(figsize=(9, 6))

for rate in ["1C", "3C", "5C"]:

    data = validation_df[
        validation_df["C_rate"] == rate
    ].sort_values("h_W_m2K")

    plt.plot(
        data["h_W_m2K"],
        data["RMSE_C"],
        marker="o",
        linewidth=2,
        label=rate
    )

plt.xlabel("Convection Coefficient (W/m²K)")
plt.ylabel("RMSE (°C)")
plt.title("Cooling Condition vs Model Validation RMSE")

plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    "gaia_lfp_cooling_RMSE_comparison.png",
    dpi=300
)

plt.show()


# ==========================================
# 10. MAXIMUM CORE TEMPERATURE
# ==========================================

plt.figure(figsize=(9, 6))

for rate in ["1C", "3C", "5C"]:

    h_values = []
    maximum_temperatures = []

    for condition, h in cooling_conditions.items():

        simulation = results[rate][condition]

        h_values.append(h)

        maximum_temperatures.append(
            simulation["core_temperature"].max()
        )

    plt.plot(
        h_values,
        maximum_temperatures,
        marker="o",
        linewidth=2,
        label=rate
    )

plt.xlabel("Convection Coefficient (W/m²K)")
plt.ylabel("Maximum Core Temperature (°C)")
plt.title("Effect of Cooling on Maximum Core Temperature")

plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    "gaia_lfp_cooling_core_temperature.png",
    dpi=300
)

plt.show()


# ==========================================
# 11. MAXIMUM SURFACE TEMPERATURE
# ==========================================

plt.figure(figsize=(9, 6))

for rate in ["1C", "3C", "5C"]:

    h_values = []
    maximum_temperatures = []

    for condition, h in cooling_conditions.items():

        simulation = results[rate][condition]

        h_values.append(h)

        maximum_temperatures.append(
            simulation["surface_temperature"].max()
        )

    plt.plot(
        h_values,
        maximum_temperatures,
        marker="o",
        linewidth=2,
        label=rate
    )

plt.xlabel("Convection Coefficient (W/m²K)")
plt.ylabel("Maximum Surface Temperature (°C)")
plt.title("Effect of Cooling on Maximum Surface Temperature")

plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(
    "gaia_lfp_cooling_surface_temperature.png",
    dpi=300
)

plt.show()

# ==========================================
# 12. COOLING EFFECTIVENESS ANALYSIS
# ==========================================

print("\n========== COOLING EFFECTIVENESS ==========")

for rate in ["1C", "3C", "5C"]:

    weak = results[rate]["Weak natural convection"]
    strong = results[rate]["Strong forced cooling"]

    core_reduction = (
        weak["core_temperature"].max()
        - strong["core_temperature"].max()
    )

    surface_reduction = (
        weak["surface_temperature"].max()
        - strong["surface_temperature"].max()
    )

    print(f"\n{rate}")

    print(
        f"Core temperature reduction: "
        f"{core_reduction:.4f} °C"
    )

    print(
        f"Surface temperature reduction: "
        f"{surface_reduction:.4f} °C"
    )
# ==========================================
# 13. PERCENTAGE COOLING EFFECTIVENESS
# ==========================================

print("\n========== PERCENTAGE COOLING EFFECTIVENESS ==========")

for rate in ["1C", "3C", "5C"]:

    weak = results[rate]["Weak natural convection"]
    strong = results[rate]["Strong forced cooling"]

    weak_core = weak["core_temperature"].max()
    strong_core = strong["core_temperature"].max()

    weak_surface = weak["surface_temperature"].max()
    strong_surface = strong["surface_temperature"].max()

    core_percentage = (
        (weak_core - strong_core)
        / (weak_core - ambient_temperature)
    ) * 100

    surface_percentage = (
        (weak_surface - strong_surface)
        / (weak_surface - ambient_temperature)
    ) * 100

    print(f"\n{rate}")

    print(f"Core reduction: {core_percentage:.2f}%")
    print(f"Surface reduction: {surface_percentage:.2f}%")

# ==========================================
# 14. CORE-SURFACE TEMPERATURE DIFFERENCE
# ==========================================

print("\n========== CORE-SURFACE TEMPERATURE DIFFERENCE ==========")

gradient_results = []

for rate in ["1C", "3C", "5C"]:

    for condition, h in cooling_conditions.items():

        simulation = results[rate][condition]

        core_temp = simulation["core_temperature"]
        surface_temp = simulation["surface_temperature"]

        temperature_difference = core_temp - surface_temp

        maximum_difference = temperature_difference.max()

        gradient_results.append({
            "C_rate": rate,
            "Cooling condition": condition,
            "h_W_m2K": h,
            "Maximum temperature difference_C": maximum_difference
        })

        print(
            f"{rate} | {condition} | "
            f"Maximum difference: {maximum_difference:.4f} °C"
        )


gradient_df = pd.DataFrame(gradient_results)

gradient_df.to_csv(
    "gaia_lfp_cooling_core_surface_difference.csv",
    index=False
)
# ==========================================
# 15. CORE-SURFACE GRADIENT COMPARISON PLOT
# ==========================================

plt.figure(figsize=(10, 6))

for rate in ["1C", "3C", "5C"]:

    rate_data = gradient_df[
        gradient_df["C_rate"] == rate
    ]

    plt.plot(
        rate_data["h_W_m2K"],
        rate_data["Maximum temperature difference_C"],
        marker="o",
        linewidth=2,
        label=rate
    )

plt.xlabel("Convection coefficient h (W/m²K)")
plt.ylabel("Maximum core-surface temperature difference (°C)")
plt.title("Effect of Cooling Intensity on Core-Surface Temperature Difference")

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "gaia_lfp_cooling_core_surface_gradient.png",
    dpi=300
)

plt.show()