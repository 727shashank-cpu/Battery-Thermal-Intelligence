
# ============================================================
# GAIA LFP HP 601300
# COMPARISON OF TWO-NODE THERMAL MODEL VALIDATION
# 1C vs 3C vs 5C
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# 1. MODEL PARAMETERS
# ============================================================

capacity_Ah = 18.0

ambient_temperature = 25.0

initial_core_temperature = 26.0
initial_surface_temperature = 26.0

core_thermal_capacitance = 1079.3  # J/K (provisional)
surface_thermal_capacitance = 25.90  # J/K

core_surface_resistance = 0.92  # K/W
surface_ambient_resistance = 8.62  # K/W

dt = 1.0  # seconds


# ============================================================
# 2. LOAD EXPERIMENTAL TEMPERATURE DATA
# ============================================================

from gaia_lfp_experimental_data import (
    time_1C, temp_1C,
    time_3C, temp_3C,
    time_5C, temp_5C
)

experimental_data = {
    "1C": (np.asarray(time_1C), np.asarray(temp_1C)),
    "3C": (np.asarray(time_3C), np.asarray(temp_3C)),
    "5C": (np.asarray(time_5C), np.asarray(temp_5C))
}


# ============================================================
# 3. LOAD HEAT GENERATION DATA
# ============================================================

heat_data = pd.read_csv("gaia_lfp_total_heat_generation.csv")


# ============================================================
# 4. SIMULATION AND VALIDATION FUNCTION
# ============================================================

def run_model(C_rate):

    current = C_rate * capacity_Ah

    rate_label = f"{C_rate:.0f}C"

    # Select heat-generation data
    rate_data = heat_data[
        heat_data["C_rate"].astype(str).str.strip()
        == rate_label
    ].copy()

    rate_data = rate_data.sort_values("DOD")

    dod_data = rate_data["DOD"].to_numpy()
    heat_data_W = rate_data["Total_heat_W"].to_numpy()

    # Calculate DOD range and simulation time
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

    # Two-node thermal simulation
    for i in range(len(time) - 1):

        dt_step = time[i + 1] - time[i]

        Tc = core_temperature[i]
        Ts = surface_temperature[i]

        heat_core_to_surface = (
            (Tc - Ts) / core_surface_resistance
        )

        heat_surface_to_ambient = (
            (Ts - ambient_temperature)
            / surface_ambient_resistance
        )

        dTc_dt = (
            heat_generation[i] - heat_core_to_surface
        ) / core_thermal_capacitance

        dTs_dt = (
            heat_core_to_surface - heat_surface_to_ambient
        ) / surface_thermal_capacitance

        core_temperature[i + 1] = (
            Tc + dTc_dt * dt_step
        )

        surface_temperature[i + 1] = (
            Ts + dTs_dt * dt_step
        )

    # Retrieve experimental data
    experimental_time, experimental_temperature = (
        experimental_data[rate_label]
    )

    # Select overlapping time range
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

    MAE = np.mean(np.abs(errors))
    RMSE = np.sqrt(np.mean(errors ** 2))
    bias = np.mean(errors)

    return {
        "rate": rate_label,
        "time": time,
        "DOD": DOD,
        "core": core_temperature,
        "surface": surface_temperature,
        "heat": heat_generation,
        "experimental_time": experimental_time,
        "experimental_temperature": experimental_temperature,
        "comparison_time": comparison_time,
        "comparison_experimental": comparison_experimental,
        "predicted": predicted_temperature,
        "errors": errors,
        "MAE": MAE,
        "RMSE": RMSE,
        "bias": bias,
        "compared_points": len(comparison_time),
        "total_points": len(experimental_time),
        "simulation_duration": time[-1],
        "experimental_duration": experimental_time[-1],
        "DOD_min": initial_DOD,
        "DOD_max": final_DOD
    }


# ============================================================
# 5. RUN ALL THREE SIMULATIONS
# ============================================================

results = {}

for rate in [1.0, 3.0, 5.0]:

    result = run_model(rate)

    results[result["rate"]] = result

    print(f"\n========== {result['rate']} MODEL VALIDATION ==========")

    print(f"MAE: {result['MAE']:.4f} °C")
    print(f"RMSE: {result['RMSE']:.4f} °C")
    print(f"Mean bias: {result['bias']:.4f} °C")

    print(
        f"Compared points: "
        f"{result['compared_points']} / "
        f"{result['total_points']}"
    )

    print(
        f"Simulation duration: "
        f"{result['simulation_duration']:.2f} seconds"
    )


# ============================================================
# 6. COMBINED EXPERIMENTAL VS SIMULATED TEMPERATURE
# ============================================================

plt.figure(figsize=(11, 7))

colors = {
    "1C": "blue",
    "3C": "green",
    "5C": "purple"
}

for rate, result in results.items():

    plt.scatter(
        result["comparison_time"] / 60,
        result["comparison_experimental"],
        color=colors[rate],
        marker="o",
        s=25,
        alpha=0.65,
        label=f"{rate} Experimental"
    )

    plt.plot(
        result["comparison_time"] / 60,
        result["predicted"],
        color=colors[rate],
        linewidth=2,
        label=f"{rate} Simulated"
    )

plt.xlabel("Time (minutes)")
plt.ylabel("Surface Temperature (°C)")

plt.title(
    "GAIA LFP - Experimental vs Simulated Temperature"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "gaia_lfp_combined_temperature_validation.png",
    dpi=300
)

plt.show()


# ============================================================
# 7. MAE AND RMSE COMPARISON
# ============================================================

rates = list(results.keys())

mae_values = [
    results[rate]["MAE"]
    for rate in rates
]

rmse_values = [
    results[rate]["RMSE"]
    for rate in rates
]

x = np.arange(len(rates))
width = 0.35

plt.figure(figsize=(9, 6))

plt.bar(
    x - width / 2,
    mae_values,
    width,
    label="MAE"
)

plt.bar(
    x + width / 2,
    rmse_values,
    width,
    label="RMSE"
)

plt.xticks(x, rates)

plt.xlabel("Discharge Rate")
plt.ylabel("Temperature Error (°C)")

plt.title(
    "GAIA LFP - Model Validation Error Comparison"
)

plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    "gaia_lfp_validation_error_comparison.png",
    dpi=300
)

plt.show()


# ============================================================
# 8. MEAN BIAS COMPARISON
# ============================================================

bias_values = [
    results[rate]["bias"]
    for rate in rates
]

plt.figure(figsize=(8, 5))

plt.bar(rates, bias_values)

plt.axhline(
    0,
    color="black",
    linestyle="--"
)

plt.xlabel("Discharge Rate")
plt.ylabel("Mean Bias (°C)")

plt.title(
    "GAIA LFP - Mean Temperature Prediction Bias"
)

plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    "gaia_lfp_validation_bias_comparison.png",
    dpi=300
)

plt.show()


# ============================================================
# 9. CREATE VALIDATION SUMMARY TABLE
# ============================================================

summary = []

for rate, result in results.items():

    summary.append({
        "C-rate": rate,
        "MAE (°C)": round(result["MAE"], 4),
        "RMSE (°C)": round(result["RMSE"], 4),
        "Mean Bias (°C)": round(result["bias"], 4),
        "Compared Points": result["compared_points"],
        "Total Experimental Points": result["total_points"],
        "Coverage (%)": round(
            100 * result["compared_points"]
            / result["total_points"],
            2
        ),
        "Simulation Duration (s)": round(
            result["simulation_duration"], 2
        ),
        "Experimental Duration (s)": round(
            result["experimental_duration"], 2
        )
    })

summary_df = pd.DataFrame(summary)

print("\n========== OVERALL VALIDATION SUMMARY ==========")
print(summary_df.to_string(index=False))

summary_df.to_csv(
    "gaia_lfp_validation_summary.csv",
    index=False
)

print("\nValidation summary saved successfully.")
