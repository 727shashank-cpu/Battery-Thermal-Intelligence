
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from gaia_lfp_experimental_data import time_1C, temp_1C


# ==========================================
# 1. BATTERY PARAMETERS
# ==========================================

capacity_Ah = 18.0
C_rate = 1.0
current = C_rate * capacity_Ah

ambient_temperature = 25.0
initial_core_temperature = 26.0
initial_surface_temperature = 26.0

# Thermal capacitances
core_thermal_capacitance = 1079.3  # J/K (provisional geometry estimate)
surface_thermal_capacitance = 25.90  # J/K

# Thermal resistances
core_surface_resistance = 0.92  # K/W
surface_ambient_resistance = 8.62  # K/W

# Simulation settings
dt = 1.0  # seconds


# ==========================================
# 2. LOAD HEAT-GENERATION DATA
# ==========================================

heat_data = pd.read_csv("gaia_lfp_total_heat_generation.csv")

data_1C = heat_data[
    heat_data["C_rate"] == "1C"
].copy()

data_1C = data_1C.sort_values("DOD")

dod_data = data_1C["DOD"].to_numpy()
heat_data_W = data_1C["Total_heat_W"].to_numpy()


# ==========================================
# 3. TIME AND DOD RELATIONSHIP
# ==========================================

initial_DOD = dod_data.min()
final_DOD = dod_data.max()

total_time = (
    (final_DOD - initial_DOD) / 100
    * capacity_Ah * 3600 / current
)

time = np.arange(0, total_time + dt, dt)

DOD = initial_DOD + (
    current * time / (capacity_Ah * 3600)
) * 100

DOD = np.clip(DOD, initial_DOD, final_DOD)


# ==========================================
# 4. HEAT GENERATION AT EACH TIME STEP
# ==========================================

heat_generation = np.interp(
    DOD,
    dod_data,
    heat_data_W
)

print("Initial heat generation:", heat_generation[0], "W")
print("Maximum heat generation:", heat_generation.max(), "W")


# ==========================================
# 5. TWO-NODE THERMAL SIMULATION
# ==========================================

core_temperature = np.zeros(len(time))
surface_temperature = np.zeros(len(time))

core_temperature[0] = initial_core_temperature
surface_temperature[0] = initial_surface_temperature

for i in range(len(time) - 1):

    heat_core_to_surface = (
        core_temperature[i] - surface_temperature[i]
    ) / core_surface_resistance

    heat_surface_to_ambient = (
        surface_temperature[i] - ambient_temperature
    ) / surface_ambient_resistance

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


# ==========================================
# 6. PLOT TEMPERATURE RESULTS
# ==========================================

plt.figure(figsize=(10, 6))

plt.plot(
    time / 60,
    core_temperature,
    label="Core Temperature",
    linewidth=2
)

plt.plot(
    time / 60,
    surface_temperature,
    label="Surface Temperature",
    linewidth=2
)

plt.axhline(
    ambient_temperature,
    linestyle="--",
    label="Ambient Temperature"
)

plt.xlabel("Time (minutes)")
plt.ylabel("Temperature (°C)")
plt.title("GAIA LFP Battery - Two-Node Thermal Model (1C)")

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("gaia_lfp_two_node_1C.png", dpi=300)
plt.show()


# ==========================================
# 7. HEAT GENERATION AND TEMPERATURE
# ==========================================

fig, ax1 = plt.subplots(figsize=(10, 6))

ax1.plot(
    time / 60,
    heat_generation,
    color="tab:red",
    label="Heat Generation",
    linewidth=2
)

ax1.set_xlabel("Time (minutes)")
ax1.set_ylabel("Heat Generation (W)", color="tab:red")
ax1.axhline(0, color="black", linestyle="--", linewidth=0.8)
ax1.tick_params(axis="y", labelcolor="tab:red")

ax2 = ax1.twinx()

ax2.plot(
    time / 60,
    core_temperature,
    color="tab:blue",
    label="Core Temperature"
)

ax2.plot(
    time / 60,
    surface_temperature,
    color="tab:green",
    label="Surface Temperature"
)

ax2.set_ylabel("Temperature (°C)")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()

ax1.legend(lines1 + lines2, labels1 + labels2, loc="best")

plt.title("Heat Generation and Temperature Response - 1C")
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("gaia_lfp_heat_temperature_1C.png", dpi=300)
plt.show()


# ==========================================
# 8. VALIDATION AGAINST EXPERIMENTAL DATA
# ==========================================

experimental_time = time_1C
experimental_temperature = temp_1C

# Compare only timestamps covered by the simulation
overlap = (
    (experimental_time >= time[0]) &
    (experimental_time <= time[-1])
)

comparison_time = experimental_time[overlap]
comparison_experimental = experimental_temperature[overlap]

predicted_temperature = np.interp(
    comparison_time,
    time,
    surface_temperature
)

errors = predicted_temperature - comparison_experimental

MAE = np.mean(np.abs(errors))
RMSE = np.sqrt(np.mean(errors**2))
bias = np.mean(errors)

print("\n========== 1C MODEL VALIDATION ==========")
print(f"MAE: {MAE:.4f} °C")
print(f"RMSE: {RMSE:.4f} °C")
print(f"Mean bias: {bias:.4f} °C")
print(
    f"Compared points: {len(comparison_time)} "
    f"/ {len(experimental_time)}"
)
print(f"Simulation ends at: {time[-1]:.2f} seconds")
print(f"Experiment ends at: {experimental_time[-1]:.2f} seconds")


# ==========================================
# 9. EXPERIMENTAL VS SIMULATED TEMPERATURE
# ==========================================

plt.figure(figsize=(10, 6))

plt.scatter(
    comparison_time / 60,
    comparison_experimental,
    label="Experimental temperature",
    color="red",
    s=25,
    alpha=0.7,
    zorder=3
)

plt.plot(
    comparison_time / 60,
    predicted_temperature,
    label="Simulated surface temperature",
    color="blue",
    linewidth=2,
    zorder=2
)

plt.xlabel("Time (minutes)")
plt.ylabel("Temperature (°C)")
plt.title("1C: Experimental vs Simulated Surface Temperature")

plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("gaia_lfp_1C_validation.png", dpi=300)
plt.show()


# ==========================================
# 10. ERROR ANALYSIS OVER TIME
# ==========================================

plt.figure(figsize=(10, 5))

plt.plot(
    comparison_time / 60,
    errors,
    marker="o",
    markersize=3,
    linewidth=1.5
)

plt.axhline(0, color="black", linestyle="--")

plt.xlabel("Time (minutes)")
plt.ylabel("Prediction Error (°C)")
plt.title("1C Model Prediction Error")

plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("gaia_lfp_1C_error_analysis.png", dpi=300)
plt.show()
