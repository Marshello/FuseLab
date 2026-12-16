# ⚡ FuseLab

## Interactive Electrothermal Fuse Simulator

**AME 310 — Virtual Thermodynamics Laboratory**  
University of Southern California  
Fall 2026

**Live Application:** [Launch FuseLab](https://fuselab.streamlit.app/)

## Overview

FuseLab is an interactive Python-based virtual thermodynamics laboratory designed to explore the transient thermal behavior of metallic fuse elements under electrical loading.

The application demonstrates the relationship between electrical resistive heating, internal energy storage, convective heat transfer, material properties, and element geometry.

The laboratory also explores real-world fuse applications, potential developments in fuse technology through 2030–2035, and future opportunities for expanding FuseLab.

## Features

- **Fuse Simulator:** Interactive thermal simulation with animated 3D CAD visualization.
- **Time-Current Curves:** Analysis of predicted melting onset time as a function of applied current.
- **Fuse Characteristics:** Exploration of material and geometric properties.
- **Mission Mode:** Guided engineering challenges with defined objectives.
- **Investigations:** Parametric studies of five independent physical variables.
- **Compare Runs:** Side-by-side comparison of two independent simulation configurations.
- **Validation:** Analytical solution comparison, numerical accuracy, energy conservation, and mass consistency checks.
- **Assumptions:** Governing equations, material properties, numerical methods, and model limitations.
- **Applications & Future Outlook:** Real-world applications, emerging protection technologies, thermodynamic relevance, and a proposed development roadmap.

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

## Project Structure

Selected core modules:

- `app.py` — Application entry point and navigation.
- `physics.py` — Governing thermal model.
- `investigations.py` — Parametric studies.
- `missions.py` — Engineering challenges.
- `validation.py` — Numerical verification.
- `future_outlook.py` — Applications and future technology outlook.

## References

- National Institute of Standards and Technology (NIST), Table 2.2.5 — Material properties.
- SIBA — Manufacturer time-current characteristic reference data.
- Eaton — Manufacturer resources on EV fuses, photovoltaic fuses, intelligent circuit protection, and high-voltage surface-mount fuses (see the Applications & Future Outlook page).

## Future Development

### Fuse Technology: 2030–2035

Potential developments include high-performance ceramic fuses, specialized high-voltage and DC protection, miniaturized electronic fuses, and intelligent or resettable protection. These are qualitative engineering considerations, not guaranteed market forecasts.

### Proposed FuseLab Roadmap

**Phase 1 — Enhanced Thermal Model**

- Temperature-dependent material properties
- Thermal radiation and terminal conduction
- Variable current profiles

**Phase 2 — Advanced Simulation**

- Spatial temperature distributions
- Complex element geometries
- Phase-change modeling and electrical arc investigation

**Phase 3 — Validation and Expansion**

- Experimental measurements and manufacturer data comparisons
- Application-specific missions and expanded educational investigations

These proposed capabilities are not currently implemented or experimentally validated.

## Model Limitations

FuseLab is an educational thermodynamic model, not a commercial fuse protection or selection tool.

The simulation assumes constant material properties, spatially uniform element temperature, constant applied current, and convective cooling.

The simulation terminates at melting onset. Electrical arcing, latent heat of fusion, physical rupture, and total fuse clearing time are not modeled.

Numerical verification establishes consistency with the governing mathematical model, not experimental accuracy.

## Author

JT Lam  
Mechanical Engineering  
University of Southern California
