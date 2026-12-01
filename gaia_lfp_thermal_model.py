import numpy as np
import matplotlib.pyplot as plt

# =====================================
# GAIA HP 601300 - LFP BATTERY
# EXPERIMENTAL REFERENCE DATA
# =====================================

time_exp = np.array([
    0, 250, 500, 750, 1000,
    1250, 1500, 1750, 2000,
    2250, 2500, 2750, 3000, 3100
])

surface_temp_exp = np.array([
    25.58, 25.58, 25.44, 25.16,
    25.09, 25.23, 25.09, 25.34,
    25.51, 25.72, 25.79, 26.07,
    26.43, 26.64
])

# =====================================
# PLOT EXPERIMENTAL DATA
# =====================================

plt.figure(figsize=(9, 5))

plt.plot(
    time_exp,
    surface_temp_exp,
    'ro-',
    label="Experimental surface temperature"
)

plt.xlabel("Time (s)")
plt.ylabel("Surface Temperature (°C)")
plt.title("GAIA LFP - Experimental Surface Temperature")
plt.grid(True)
plt.legend()

plt.tight_layout()
plt.show()


# =====================================
# THERMAL PARAMETERS FROM RESEARCH PAPER
# =====================================

surface_thermal_capacitance = 25.90  # J/K

core_surface_resistance = 0.92      # K/W

surface_ambient_resistance = 8.62   # K/W

ambient_temperature = 25.0          # °C


# =====================================
# CORE TEMPERATURE ESTIMATION
# =====================================

# Rate of change of surface temperature
dT_surface_dt = np.gradient(
    surface_temp_exp,
    time_exp
)

# Calculate core temperature
core_temp_est = (
    surface_temp_exp
    + (core_surface_resistance /
       surface_ambient_resistance)
      * (surface_temp_exp - ambient_temperature)
    + core_surface_resistance
      * surface_thermal_capacitance
      * dT_surface_dt
)

# Display results
for t, ts, tc in zip(
    time_exp,
    surface_temp_exp,
    core_temp_est
):
    print(
        f"Time: {t:4d} s | "
        f"Surface: {ts:.2f} °C | "
        f"Estimated Core: {tc:.2f} °C"
    )

temperature_difference = core_temp_est - surface_temp_exp

print("\nCore-Surface Temperature Difference:")

for t, difference in zip(time_exp, temperature_difference):
    print(
        f"Time: {t:4d} s | "
        f"Temperature Difference: {difference:.4f} °C"
    )




max_difference = np.max(temperature_difference)
max_index = np.argmax(temperature_difference)

min_difference = np.min(temperature_difference)
min_index = np.argmin(temperature_difference)

print("\nTemperature Difference Analysis")

print(
    f"Maximum Difference: {max_difference:.4f} °C"
)
print(
    f"Occurs at: {time_exp[max_index]} seconds"
)

print(
    f"Minimum Difference: {min_difference:.4f} °C"
)
print(
    f"Occurs at: {time_exp[min_index]} seconds"
)
# =====================================
# CORE VS SURFACE TEMPERATURE
# =====================================

plt.figure(figsize=(10, 6))

plt.plot(
    time_exp,
    surface_temp_exp,
    'bo-',
    label="Surface Temperature"
)

plt.plot(
    time_exp,
    core_temp_est,
    'r^-',
    label="Estimated Core Temperature"
)

plt.xlabel("Time (s)")
plt.ylabel("Temperature (°C)")

plt.title(
    "GAIA LFP - Core and Surface Temperature"
)

plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    "gaia_core_surface_temperature.png",
    dpi=300
)

plt.show()




plt.figure(figsize=(9, 5))

plt.plot(
    time_exp,
    temperature_difference,
    'bo-',
    label="Core-Surface Temperature Difference"
)

plt.axhline(
    y=0,
    color='red',
    linestyle='--',
    label="Equal Temperature"
)

plt.xlabel("Time (s)")
plt.ylabel("Temperature Difference (°C)")
plt.title("GAIA LFP - Core-Surface Temperature Difference")

plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(
    "gaia_core_surface_temperature_difference.png",
    dpi=300
)
plt.show()








published_gradient_limit = 0.2

difference_from_limit = (
    max_difference - published_gradient_limit
)

print("\nComparison with Published Research")

print(
    f"Published approximate limit: "
    f"{published_gradient_limit:.4f} °C"
)

print(
    f"Our maximum gradient: "
    f"{max_difference:.4f} °C"
)

print(
    f"Difference: "
    f"{difference_from_limit:.4f} °C"
)




max_core_temp = np.max(core_temp_est)
max_core_index = np.argmax(core_temp_est)

max_surface_temp = np.max(surface_temp_exp)
max_surface_index = np.argmax(surface_temp_exp)

print("\nMaximum Temperature Analysis")

print(
    f"Maximum Core Temperature: "
    f"{max_core_temp:.2f} °C"
)

print(
    f"Occurs at: {time_exp[max_core_index]} seconds"
)

print(
    f"Maximum Surface Temperature: "
    f"{max_surface_temp:.2f} °C"
)

print(
    f"Occurs at: {time_exp[max_surface_index]} seconds"
)


average_difference = np.mean(temperature_difference)

print(
    f"Average Core-Surface Temperature Difference: "
    f"{average_difference:.4f} °C"
)