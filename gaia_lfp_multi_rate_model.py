
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import UnivariateSpline

def calculate_smoothed_derivative(time, temperature):

    smoothing_sigma = 0.1  # Assumed digitisation uncertainty (°C)

    spline = UnivariateSpline(
        time,
        temperature,
        s=len(time) * smoothing_sigma**2
    )

    smoothed_temperature = spline(time)
    temperature_derivative = spline.derivative()(time)

    return smoothed_temperature, temperature_derivative
# GAIA HP 601300 - 18 Ah LFP battery

# Thermal parameters
surface_thermal_capacitance = 25.90  # J/K
core_surface_resistance = 0.92       # K/W
surface_ambient_resistance = 8.62    # K/W

# Temperature conditions
ambient_temperature = 25.0  # °C

# Experimental time data (seconds)

time_1C = np.array([
    0, 250, 500, 750, 1000,
    1250, 1500, 1750, 2000,
    2250, 2500, 2750, 3000, 3100
])

surface_temp_1C = np.array([
    25.58, 25.58, 25.44, 25.16,
    25.09, 25.23, 25.09, 25.34,
    25.51, 25.72, 25.79, 26.07,
    26.43, 26.64
])




# Digitised experimental data for 3C discharge
time_3C = np.array([
    13.1086, 56.8040, 96.1298, 152.9338,
    196.6292, 227.2160, 262.1723, 297.1286,
    327.7154, 367.0412, 406.3670, 450.0624,
    493.7578, 524.3446, 576.7790, 598.6267,
    637.9526, 668.5393, 707.8652, 738.4519,
    773.4082, 812.7341, 838.9513, 873.9076,
    917.6030, 956.9288, 1004.9938, 1035.5805
])

surface_temp_3C = np.array([
    25.8383, 26.0180, 26.0778, 26.1377,
    25.9581, 26.1976, 26.0778, 26.1377,
    26.3772, 26.5569, 26.4970, 26.6766,
    26.9162, 26.7365, 27.0958, 27.3952,
    27.3952, 27.5749, 27.8743, 28.1138,
    28.3533, 28.3533, 28.4731, 28.7725,
    29.3713, 29.3713, 29.6108, 30.0299
])




# Digitised experimental data for 5C discharge
time_5C = np.array([
    2.800676, 37.87078, 86.08117,
    138.6687, 178.116, 217.5104,
    261.3612, 296.3697, 331.4046,
    370.799, 405.8162, 445.2547,
    467.0965, 502.1137, 523.9379,
    567.7711, 589.5952, 611.4458
])

surface_temp_5C = np.array([
    25.84337, 25.96386, 26.20482,
    26.50602, 26.68675, 27.22892,
    27.28916, 27.83133, 28.19277,
    28.73494, 29.21687, 29.45783,
    30.06024, 30.54217, 31.26506,
    31.44578, 32.16867, 32.71084
])



# Smooth surface temperatures and calculate derivatives
smooth_temp_1C, dT_1C = calculate_smoothed_derivative(
    time_1C, surface_temp_1C
)

smooth_temp_3C, dT_3C = calculate_smoothed_derivative(
    time_3C, surface_temp_3C
)

smooth_temp_5C, dT_5C = calculate_smoothed_derivative(
    time_5C, surface_temp_5C
)

# Estimate core temperatures

core_temp_1C = (
    smooth_temp_1C
    + (core_surface_resistance / surface_ambient_resistance)
    * (smooth_temp_1C - ambient_temperature)
    + core_surface_resistance
    * surface_thermal_capacitance
    * dT_1C
)

core_temp_3C = (
    smooth_temp_3C
    + (core_surface_resistance / surface_ambient_resistance)
    * (smooth_temp_3C - ambient_temperature)
    + core_surface_resistance
    * surface_thermal_capacitance
    * dT_3C
)

core_temp_5C = (
    smooth_temp_5C
    + (core_surface_resistance / surface_ambient_resistance)
    * (smooth_temp_5C - ambient_temperature)
    + core_surface_resistance
    * surface_thermal_capacitance
    * dT_5C
)


# Calculate core-surface temperature differences
delta_T_1C = core_temp_1C - smooth_temp_1C
delta_T_3C = core_temp_3C - smooth_temp_3C
delta_T_5C = core_temp_5C - smooth_temp_5C


print("\n========== CORE-SURFACE TEMPERATURE DIFFERENCE ==========")

print(f"1C Maximum difference: {np.max(delta_T_1C):.4f} °C")
print(f"3C Maximum difference: {np.max(delta_T_3C):.4f} °C")
print(f"5C Maximum difference: {np.max(delta_T_5C):.4f} °C")


# Time at which maximum temperature difference occurs
print("\n========== TIME OF MAXIMUM TEMPERATURE DIFFERENCE ==========")

print(f"1C: {time_1C[np.argmax(delta_T_1C)]:.2f} s")
print(f"3C: {time_3C[np.argmax(delta_T_3C)]:.2f} s")
print(f"5C: {time_5C[np.argmax(delta_T_5C)]:.2f} s")

# Display results for each discharge rate

print("\n========== 1C DISCHARGE ==========")

for t, ts, tc in zip(time_1C, surface_temp_1C, core_temp_1C):
    print(f"Time: {t:7.2f} s | Surface: {ts:.2f} °C | Core: {tc:.2f} °C")


print("\n========== 3C DISCHARGE ==========")

for t, ts, tc in zip(time_3C, surface_temp_3C, core_temp_3C):
    print(f"Time: {t:7.2f} s | Surface: {ts:.2f} °C | Core: {tc:.2f} °C")


print("\n========== 5C DISCHARGE ==========")

for t, ts, tc in zip(time_5C, surface_temp_5C, core_temp_5C):
    print(f"Time: {t:7.2f} s | Surface: {ts:.2f} °C | Core: {tc:.2f} °C")





plt.figure(figsize=(10, 6))

plt.plot(time_1C, delta_T_1C, label="1C")
plt.plot(time_3C, delta_T_3C, label="3C")
plt.plot(time_5C, delta_T_5C, label="5C")

plt.xlabel("Time (s)")
plt.ylabel("Core - Surface Temperature (°C)")
plt.title("Core-Surface Temperature Difference During LFP Discharge")

plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()



# Exclude first and last points for a more reliable comparison

print("\n========== INTERIOR MAXIMUM TEMPERATURE DIFFERENCE ==========")

print(f"1C: {np.max(delta_T_1C[1:-1]):.4f} °C")
print(f"3C: {np.max(delta_T_3C[1:-1]):.4f} °C")
print(f"5C: {np.max(delta_T_5C[1:-1]):.4f} °C")



plt.figure(figsize=(10, 6))

plt.scatter(time_5C, surface_temp_5C,
            label="Raw digitised data")

plt.plot(time_5C, smooth_temp_5C,
         label="Smoothed data")

plt.xlabel("Time (s)")
plt.ylabel("Surface Temperature (°C)")
plt.title("5C Surface Temperature: Raw vs Smoothed")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


print("\n========== 5C DERIVATIVE CHECK ==========")

print("Final surface temperature:",
      smooth_temp_5C[-1])

print("Final temperature derivative:",
      dT_5C[-1])

print("Previous temperature derivative:",
      dT_5C[-2])




# ==========================================
# COMBINED SURFACE AND CORE TEMPERATURE GRAPH
# ==========================================

plt.figure(figsize=(12, 7))

# 1C
plt.plot(
    time_1C, smooth_temp_1C,
    linestyle="--",
    label="1C Experimental Surface"
)

plt.plot(
    time_1C, core_temp_1C,
    linestyle="-",
    label="1C Calculated Core"
)

# 3C
plt.plot(
    time_3C, smooth_temp_3C,
    linestyle="--",
    label="3C Experimental Surface"
)

plt.plot(
    time_3C, core_temp_3C,
    linestyle="-",
    label="3C Calculated Core"
)

# 5C
plt.plot(
    time_5C, smooth_temp_5C,
    linestyle="--",
    label="5C Experimental Surface"
)

plt.plot(
    time_5C, core_temp_5C,
    linestyle="-",
    label="5C Calculated Core"
)

plt.xlabel("Time (s)")
plt.ylabel("Temperature (°C)")

plt.title(
    "Experimental Surface and Estimated Core "
    "Temperatures During LFP Discharge"
)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "LFP_Core_and_Surface_Temperature_Comparison.png",
    dpi=300
)

plt.show()