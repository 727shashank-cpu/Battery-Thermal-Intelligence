
# ============================================================
# GAIA LFP HP 601300 - TWO NODE THERMAL MODEL (3C)
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from gaia_lfp_experimental_data import time_3C, temp_3C


# ============================================================
# 1. MODEL PARAMETERS
# ============================================================

capacity_Ah = 18.0

C_rate = 3.0
current = C_rate * capacity_Ah

ambient_temperature = 25.0

initial_core_temperature = 26.0
initial_surface_temperature = 26.0

core_thermal_capacitance = 1079.3  # J/K (provisional)
surface_thermal_capacitance = 25.90  # J/K

core_surface_resistance = 0.92  # K/W
surface_ambient_resistance = 8.62  # K/W

dt = 1.0  # seconds


# ============================================================
# 2. LOAD 3C HEAT GENERATION DATA
# ============================================================

heat_data = pd.read_csv("gaia_lfp_total_heat_generation.csv")

data_3C = heat_data[
    heat_data["C_rate"].astype(str).str.strip() == "3C"
].copy()

data_3C = data_3C.sort_values("DOD")

dod_data = data_3C["DOD"].to_numpy()
heat_data_W = data_3C["Total_heat_W"].to_numpy()

print("========== 3C EXPERIMENTAL HEAT DATA ==========")
print("Number of heat data points:", len(dod_data))
print("DOD range:", dod_data.min(), "-", dod_data.max(), "%")


# ============================================================
# 3. CALCULATE DISCHARGE TIME AND DOD
# ============================================================

initial_DOD = dod_data.min()
final_DOD = dod_data.max()

total_time = (
    (final_DOD - initial_DOD) / 100
    * capacity_Ah * 3600 / current
)

time = np.arange(0, total_time, dt)
time = np.append(time, total_time)

DOD = initial_DOD + (
    current * time / (capacity_Ah * 3600)
) * 100

DOD = np.clip(DOD, initial_DOD, final_DOD)


# ============================================================
# 4. INTERPOLATE HEAT GENERATION
# ============================================================

heat_generation = np.interp(
    DOD,
    dod_data,
    heat_data_W
)


# ============================================================
# 5. INITIALISE TEMPERATURE ARRAYS
# ============================================================

core_temperature = np.zeros(len(time))
surface_temperature = np.zeros(len(time))

core_temperature[0] = initial_core_temperature
surface_temperature[0] = initial_surface_temperature


# ============================================================
# 6. TWO NODE THERMAL SIMULATION
# ============================================================

for i in range(len(time) - 1):

    dt_step = time[i + 1] - time[i]

    Tc = core_temperature[i]
    Ts = surface_temperature[i]

    # Heat transferred from core to surface
    heat_core_to_surface = (
        (Tc - Ts) / core_surface_resistance
    )

    # Heat lost from surface to ambient
    heat_surface_to_ambient = (
        (Ts - ambient_temperature)
        / surface_ambient_resistance
    )

    # Core energy balance
    dTc_dt = (
        heat_generation[i] - heat_core_to_surface
    ) / core_thermal_capacitance

    # Surface energy balance
    dTs_dt = (
        heat_core_to_surface - heat_surface_to_ambient
    ) / surface_thermal_capacitance

    # Euler time integration
    core_temperature[i + 1] = (
        Tc + dTc_dt * dt_step
    )

    surface_temperature[i + 1] = (
        Ts + dTs_dt * dt_step
    )


# ============================================================
# 7. PLOT CORE AND SURFACE TEMPERATURE
# ============================================================

plt.figure(figsize=(10, 6))

plt.plot(
    time / 60,
    core_temperature,
    label="Core temperature",
    linewidth=2
)

plt.plot(
    time / 60,
    surface_temperature,
    label="Surface temperature",
    linewidth=2
)

plt.axhline(
    ambient_temperature,
    color="black",
    linestyle="--",
    label="Ambient temperature"
)

plt.xlabel("Time (minutes)")
plt.ylabel("Temperature (°C)")
plt.title("GAIA LFP 3C - Two Node Thermal Model")

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("gaia_lfp_3C_core_surface_temperature.png", dpi=300)
plt.show()


# ============================================================
# 8. PLOT HEAT GENERATION
# ============================================================

plt.figure(figsize=(10, 6))

plt.plot(
    DOD,
    heat_generation,
    linewidth=2
)

plt.xlabel("Depth of Discharge (%)")
plt.ylabel("Total Heat Generation (W)")
plt.title("GAIA LFP 3C - Heat Generation vs DOD")

plt.grid(True)
plt.tight_layout()

plt.savefig("gaia_lfp_3C_heat_generation.png", dpi=300)
plt.show()


# ============================================================
# 9. VALIDATION AGAINST EXPERIMENTAL DATA
# ============================================================

experimental_time = np.asarray(time_3C)
experimental_temperature = np.asarray(temp_3C)

# Keep only experimental points inside simulation time range
overlap = (
    (experimental_time >= time[0])
    & (experimental_time <= time[-1])
)

comparison_time = experimental_time[overlap]

comparison_experimental = (
    experimental_temperature[overlap]
)

# Interpolate simulated surface temperature
predicted_temperature = np.interp(
    comparison_time,
    time,
    surface_temperature
)

# Calculate errors
errors = (
    predicted_temperature - comparison_experimental
)

# Mean Absolute Error
MAE = np.mean(np.abs(errors))

# Root Mean Square Error
RMSE = np.sqrt(np.mean(errors ** 2))

# Mean Bias
bias = np.mean(errors)


# ============================================================
# 10. PRINT VALIDATION RESULTS
# ============================================================

print("\n========== 3C MODEL VALIDATION ==========")

print(f"MAE: {MAE:.4f} °C")
print(f"RMSE: {RMSE:.4f} °C")
print(f"Mean bias: {bias:.4f} °C")

print(
    "Compared points:",
    len(comparison_time),
    "/",
    len(experimental_time)
)

print(
    f"Simulation duration: {time[-1]:.2f} seconds"
)

print(
    f"Experimental duration: "
    f"{experimental_time[-1]:.2f} seconds"
)


# ============================================================
# 11. PLOT EXPERIMENTAL VS SIMULATED TEMPERATURE
# ============================================================

plt.figure(figsize=(10, 6))

plt.scatter(
    comparison_time / 60,
    comparison_experimental,
    label="Experimental temperature",
    color="red",
    s=30,
    alpha=0.7
)

plt.plot(
    comparison_time / 60,
    predicted_temperature,
    label="Simulated surface temperature",
    color="blue",
    linewidth=2
)

plt.xlabel("Time (minutes)")
plt.ylabel("Surface Temperature (°C)")
plt.title("GAIA LFP 3C - Experimental vs Simulated")

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("gaia_lfp_3C_validation.png", dpi=300)
plt.show()


# ============================================================
# 12. PLOT TEMPERATURE PREDICTION ERROR
# ============================================================

plt.figure(figsize=(10, 6))

plt.plot(
    comparison_time / 60,
    errors,
    marker="o",
    markersize=4,
    linewidth=1.5
)

plt.axhline(
    0,
    color="black",
    linestyle="--"
)

plt.xlabel("Time (minutes)")
plt.ylabel("Prediction Error (°C)")
plt.title("GAIA LFP 3C - Temperature Prediction Error")

plt.grid(True)
plt.tight_layout()

plt.savefig("gaia_lfp_3C_error_analysis.png", dpi=300)
plt.show()

