
# ⚡ FuseLab

## Interactive Electrothermal Fuse Simulator

**AME 310 — Virtual Thermodynamics Laboratory**  
University of Southern California  
Fall 2026

## Overview

FuseLab is an interactive Python-based virtual thermodynamics laboratory designed to explore the transient thermal behavior of metallic fuse elements under electrical loading.

The application demonstrates the relationship between electrical resistive heating, internal energy storage, convective heat transfer, material properties, and element geometry.

## Features

- **Fuse Simulator:** Interactive thermal simulation with animated 3D CAD visualization.
- **Time-Current Curves:** Analysis of predicted melting onset time as a function of applied current.
- **Fuse Characteristics:** Exploration of material and geometric properties.
- **Mission Mode:** Guided engineering challenges with defined objectives.
- **Investigations:** Parametric studies of five independent physical variables.
- **Compare Runs:** Side-by-side comparison of two independent simulation configurations.
- **Validation:** Analytical solution comparison, numerical accuracy, energy conservation, and mass consistency checks.
- **Assumptions:** Governing equations, material properties, numerical methods, and model limitations.

## Governing Physics

The fuse element is modeled as a closed, lumped thermal system governed by the First Law of Thermodynamics.

$$
mc_p\frac{dT}{dt}=I^2R-hA_s(T-T_\infty)
$$

The model accounts for:

- Electrical resistive heating
- Transient internal energy storage
- Convective heat transfer
- Material-dependent melting onset
- Conservation of mass and energy

## Technologies

- Python 3.12
- Streamlit
- NumPy
- SciPy
- Pandas
- Plotly
- Matplotlib
- NumPy-STL
- Onshape CAD

## Running Locally

Install the required Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Launch the application:

```bash
python -m streamlit run app.py
```

## References

- National Institute of Standards and Technology (NIST), Table 2.2.5 — Material properties.
- SIBA — Manufacturer time-current characteristic reference data.

## Model Limitations

FuseLab is an educational thermodynamic model, not a commercial fuse protection or selection tool.

The simulation assumes constant material properties, spatially uniform element temperature, constant applied current, and convective cooling.

The simulation terminates at melting onset. Electrical arcing, latent heat of fusion, physical rupture, and total fuse clearing time are not modeled.

Numerical verification establishes consistency with the governing mathematical model, not experimental accuracy.

## Author

JT Lam  
Mechanical Engineering  
University of Southern California
