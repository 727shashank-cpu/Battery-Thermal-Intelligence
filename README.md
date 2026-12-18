# Battery Thermal Intelligence

### Computational Modelling and Thermal Analysis of Lithium-Ion Batteries

**Project Focus:** Battery Thermal Modelling | Heat Generation | Thermal Management | Numerical Simulation

---

## 1. Overview

Battery Thermal Intelligence is a computational engineering project focused on investigating the thermal behaviour of lithium-ion batteries through mathematical modelling and numerical simulation.

The project initially explores the thermal behaviour of Nickel Manganese Cobalt (NMC) and Lithium Iron Phosphate (LFP) batteries using lumped thermal models. It subsequently focuses on the **GAIA HP 601300 (18 Ah) LFP cylindrical cell**, developing a reduced-order two-node thermal model to investigate its internal and surface temperature behaviour.

The model is evaluated using experimental temperature data digitised from published research. Further investigations examine heat-generation mechanisms, internal temperature gradients, thermal radiation, surface emissivity and different convective cooling conditions.

Python is used for numerical implementation, data processing, simulation and graphical analysis.

## 2. Project Objectives

- Develop mathematical models to investigate lithium-ion battery thermal behaviour.
- Study heat generation due to reaction, ohmic and reversible contributions.
- Implement lumped and two-node thermal models.
- Analyse core and surface temperature evolution.
- Compare simulated surface temperatures with published experimental data.
- Investigate the influence of thermal parameters on model predictions.
- Study thermal radiation and surface emissivity effects.
- Evaluate different convective cooling conditions.
- Understand the influence of cooling on internal temperature gradients.

## 3. Battery Cell Under Investigation

The primary cell investigated in the later stages of the project is the GAIA HP 601300 LFP cylindrical cell.

| Specification | Value |
|---|---|
| Battery chemistry | Lithium Iron Phosphate (LFP) |
| Manufacturer | GAIA |
| Model | HP 601300 |
| Nominal capacity | 18 Ah |
| Cell diameter | 60 mm |
| Total height | 159 mm |
| Height excluding terminals | 130 mm |
| Approximate mass | 930 g |

The experimental thermal behaviour and heat-generation characteristics are based primarily on the published study by Capron et al. (2015).

## 4. Methodology

The project progresses through the following stages:

### 4.1 Initial Thermal Modelling

Development of lumped thermal models to investigate battery temperature evolution under different operating conditions.

### 4.2 NMC and LFP Comparative Analysis

Comparison of thermal behaviour and heat-generation characteristics of NMC and LFP battery chemistries.

### 4.3 Experimental Data Analysis

Extraction and processing of published GAIA LFP experimental temperature data at 1C, 3C and 5C discharge rates using WebPlotDigitizer.

### 4.4 Heat Generation Characterisation

Investigation of three major heat-generation contributions:

- Reaction heat
- Ohmic heat
- Reversible heat

Total heat generation is represented as:

\[
\dot Q_{\mathrm{total}} =
\dot Q_{\mathrm{reaction}}+
\dot Q_{\mathrm{ohmic}}+
\dot Q_{\mathrm{reversible}}
\]

### 4.5 Two-Node Thermal Modelling

Development of a reduced-order thermal network consisting of two nodes:

- Core node
- Surface node

The governing equations are:

\[
C_c\frac{dT_c}{dt}
=
\dot Q_{\mathrm{total}}
-
\frac{T_c-T_s}{R_c}
\]

\[
C_s\frac{dT_s}{dt}
=
\frac{T_c-T_s}{R_c}
-
\frac{T_s-T_\infty}{R_u}
\]

The equations are solved numerically using Euler's method.

### 4.6 Model Validation

Comparison of simulated surface temperatures with digitised experimental measurements at 1C, 3C and 5C discharge rates.

Model performance is evaluated using Mean Absolute Error (MAE), Root Mean Square Error (RMSE) and prediction bias.

### 4.7 Radiation and Emissivity Analysis

Investigation of radiative heat transfer using the Stefan–Boltzmann equation:

\[
\dot Q_{\mathrm{rad}}
=
\varepsilon\sigma A_s
(T_s^4-T_\infty^4)
\]

Different representative stainless-steel surface emissivity conditions are examined.

### 4.8 Cooling Condition and Sensitivity Analysis

Investigation of five convective cooling conditions, ranging from weak natural convection to strong forced convection.

The influence of convection coefficients on core temperature, surface temperature, model error and core–surface temperature differences is analysed.

## 5. Key Results

### Baseline Two-Node Model Validation

| Discharge rate | MAE (°C) | RMSE (°C) |
|---|---:|---:|
| 1C | 0.3605 | 0.4291 |
| 3C | 0.2471 | 0.3043 |
| 5C | 0.2865 | 0.3361 |

### Cooling Condition Analysis

Comparing weak natural convection (\(h=2\ \mathrm{W/m^2K}\)) with strong forced convection (\(h=30\ \mathrm{W/m^2K}\)):

| Discharge rate | Core temperature reduction (°C) | Surface temperature reduction (°C) |
|---|---:|---:|
| 1C | 0.6347 | 0.7852 |
| 3C | 0.8604 | 2.5846 |
| 5C | 0.7048 | 3.2691 |

The simulations demonstrate that stronger convective cooling reduces predicted cell temperatures. They also show that stronger surface cooling can increase the core–surface temperature difference.

## 6. Tools and Technologies

- **Python:** Numerical modelling and simulation.
- **NumPy:** Numerical calculations and array operations.
- **Pandas:** Dataset processing and analysis.
- **Matplotlib:** Scientific plotting and visualisation.
- **WebPlotDigitizer:** Digitisation of published experimental graphs.
- **Git and GitHub:** Version control and project management.
- **Visual Studio Code:** Development environment.

## 7. Running the Project

Clone the repository:

```bash
git clone https://github.com/727shashank-cpu/Battery-Thermal-Intelligence.git
```

Navigate into the project directory:

```bash
cd Battery-Thermal-Intelligence
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on Linux:

```bash
source venv/bin/activate
```

Install the required libraries:

```bash
pip install numpy pandas matplotlib
```

Run the cooling-condition analysis:

```bash
python3 gaia_lfp_cooling_condition_analysis.py
```

Other simulation scripts can be executed individually when their required input datasets are available.

## 8. Project Limitations

The following limitations should be considered when interpreting the results:

- Experimental temperature data were digitised from published graphs because the original numerical datasets were unavailable.
- The two-node model is a reduced-order approximation and does not reproduce the spatially distributed thermal model used in the original research paper.
- Simulated core temperatures have not been independently validated against internal experimental measurements.
- Some thermal parameters are model inputs and have not been independently established through dedicated experiments on the exact GAIA cell.
- Thermal properties are treated as constant.
- Emissivity and cooling conditions represent modelling scenarios rather than fully characterised experimental conditions.

Therefore, the results should be interpreted as computational predictions and comparative analyses within the assumptions of the model.

## 9. References

**Primary Research Reference**

Capron, O., Samba, A., Omar, N., Van Den Bossche, P., & Van Mierlo, J. (2015). Thermal Behaviour Investigation of a Large and High Power Lithium Iron Phosphate Cylindrical Cell. *Energies, 8*(9), 10017–10042.

https://doi.org/10.3390/en80910017

**Manufacturer Documentation**

GAIA Akkumulatorenwerke GmbH. (2009). HP 601300 LFP Technical Datasheet.

**Data Digitisation**

WebPlotDigitizer: https://automeris.io/WebPlotDigitizer/

## 10. Project Status

The major computational modelling and simulation studies have been completed.

The project currently covers initial thermal modelling, NMC–LFP comparison, experimental data analysis, heat-generation characterisation, two-node thermal modelling, model validation, radiation and emissivity analysis, and cooling-condition studies.

Further work is focused on documentation, code organisation and presentation of the computational results.

---

**Developed as an independent engineering research project.**

**Repository:** https://github.com/727shashank-cpu/Battery-Thermal-Intelligence
