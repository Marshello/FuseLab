import streamlit as st
from controls import persistent_widget
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from visual_style import style_2d_chart

from scipy.integrate import cumulative_trapezoid
from physics import simulate_fuse, fuse_properties, time_to_melt
from materials import MATERIALS, MATERIAL_SOURCE, MATERIAL_SOURCE_URL


# ==================================================
# MODEL VALIDATION PAGE
# ==================================================

def validation_page():

    def show_chart(fig):
        st.plotly_chart(style_2d_chart(fig, height=400), width="stretch", theme=None)

    st.markdown("""<style>
    div[data-testid="stMetricValue"] {font-size: 1.65rem;}
    div[data-testid="stMetricLabel"] p {font-size: 1rem;}
    </style>""", unsafe_allow_html=True)

    st.header("Model Validation")

    st.write(
        "Evaluate the numerical accuracy, conservation laws, "
        "and physical consistency of the FuseLab thermal model."
    )


    # ==================================================
    # BASELINE CONDITIONS
    # ==================================================

    st.subheader("Validation Conditions")

    col1, col2, col3 = st.columns(3)

    with col1:
        current = persistent_widget(st.number_input, 
            "Applied Current (A)",
            min_value=0.0,
            max_value=200.0,
            value=60.0, key="validation_34")

        diameter = persistent_widget(st.number_input, 
            "Element Diameter (mm)",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.05, key="validation_41")

    with col2:
        ambient = persistent_widget(st.number_input, 
            "Ambient Temperature (°C)",
            min_value=0.0,
            max_value=80.0,
            value=25.0, key="validation_50")

        length = persistent_widget(st.number_input, 
            "Element Length (mm)",
            min_value=10.0,
            max_value=100.0,
            value=50.0, key="validation_57")

    with col3:
        duration = persistent_widget(st.number_input, 
            "Simulation Duration (s)",
            min_value=1,
            max_value=300,
            value=60, key="validation_65")

        h = persistent_widget(st.number_input, 
            "Heat Transfer Coefficient (W/m²K)",
            min_value=10.0,
            max_value=200.0,
            value=50.0, key="validation_72")

    material = persistent_widget(st.selectbox, "Element Material", list(MATERIALS), key="validation_material")
    st.caption(f"Melting threshold: {MATERIALS[material]['melting_temp']:.2f} °C")
    st.markdown(f"[Material reference (NIST, Table 2.2.5)]({MATERIAL_SOURCE_URL})")

    geometry = {
        "material": material,
        "diameter": diameter / 1000,
        "length": length / 1000,
        "h": h
    }

    result = simulate_fuse(
        current=current,
        ambient=ambient,
        duration=duration,
        **geometry
    )

    p = result["properties"]

    time = result["time"]
    numerical = result["temperature"]
    analytical = result["analytical_temperature"]

    tests = []

    def add_test(name, error, tolerance, unit):

        tests.append({
            "Validation Test": name,
            "Calculated Error": f"{error:.3e} {unit}",
            "Acceptance Limit": f"{tolerance:.3e} {unit}",
            "Status": "PASS" if error <= tolerance else "FAIL"
        })

    # ==================================================
    # TEST 1 - ANALYTICAL SOLUTION
    # ==================================================

    temperature_error = numerical - analytical

    rmse = np.sqrt(
        np.mean(temperature_error**2)
    )

    add_test(
        "Analytical Solution (RMSE)",
        rmse,
        0.01,
        "°C"
    )

    # ==================================================
    # TEST 2 - MAXIMUM NUMERICAL ERROR
    # ==================================================

    max_error = np.max(
        np.abs(temperature_error)
    )

    add_test(
        "Maximum Temperature Error",
        max_error,
        0.05,
        "°C"
    )

    # ==================================================
    # TEST 3 - INDEPENDENT ENERGY BALANCE
    # ==================================================

    heat_loss_rate = (
        h * p["surface_area"]
        * (numerical - ambient)
    )

    independent_heat_loss = cumulative_trapezoid(
        heat_loss_rate,
        time,
        initial=0
    )

    energy_residual = (
        result["electrical_energy"]
        - result["stored_energy"]
        - independent_heat_loss
    )

    energy_input = result["electrical_energy"][-1]

    energy_error = np.max(
        np.abs(energy_residual)
    )

    if energy_input > 0:
        energy_error_percent = (
            energy_error / energy_input * 100
        )
    else:
        energy_error_percent = 0.0

    add_test(
        "Energy Conservation",
        energy_error_percent,
        0.1,
        "%"
    )

    # ==================================================
    # TEST 4 - GEOMETRY AND MASS CONSISTENCY
    # ==================================================

    density = MATERIALS[material]["density"]

    theoretical_mass = (
        density
        * np.pi
        * (diameter / 2000)**2
        * (length / 1000)
    )

    mass_error = (
        abs(p["mass"] - theoretical_mass)
        / theoretical_mass
        * 100
    )

    add_test(
        "Geometry and Mass Consistency",
        mass_error,
        0.001,
        "%"
    )

    # ==================================================
    # TEST 5 - ZERO CURRENT CONDITION
    # ==================================================

    zero_current = simulate_fuse(
        current=0,
        ambient=ambient,
        duration=duration,
        **geometry
    )

    zero_current_error = np.max(
        np.abs(
            zero_current["temperature"] - ambient
        )
    )

    add_test(
        "Zero Current Condition",
        zero_current_error,
        0.001,
        "°C"
    )

    # ==================================================
    # TEST 6 - STEADY STATE CONDITION
    # ==================================================

    # Select a current that produces a theoretical
    # equilibrium temperature 100°C above ambient.

    steady_current = np.sqrt(
        100 * p["thermal_conductance"]
        / p["resistance"]
    )

    steady_result = simulate_fuse(
        current=steady_current,
        ambient=ambient,
        duration=15 * p["tau"],
        **geometry
    )

    theoretical_steady_temperature = ambient + 100

    steady_error = abs(
        steady_result["temperature"][-1]
        - theoretical_steady_temperature
    )

    add_test(
        "Steady State Condition",
        steady_error,
        0.01,
        "°C"
    )

    # ==================================================
    # TEST 7 - MELTING ONSET TIME
    # ==================================================

    # Select a current that guarantees melting
    # within the validation simulation.

    melting_current = np.sqrt(
        2 * p["thermal_conductance"]
        * (p["melting_temp"] - ambient)
        / p["resistance"]
    )

    predicted_melting_time = p["tau"] * np.log(2)

    melting_result = simulate_fuse(
        current=melting_current,
        ambient=ambient,
        duration=5 * p["tau"],
        **geometry
    )

    if melting_result["melted"]:

        numerical_melting_time = (
            melting_result["time"][-1]
        )

        melting_error = abs(
            numerical_melting_time
            - predicted_melting_time
        )

    else:
        melting_error = np.inf

    add_test(
        "Melting Onset Time",
        melting_error,
        0.01,
        "s"
    )

    # ==================================================
    # VALIDATION SUMMARY
    # ==================================================


    st.subheader("Validation Summary")

    passed = sum(
        test["Status"] == "PASS"
        for test in tests
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Tests Passed",
        f"{passed}/{len(tests)}"
    )

    col2.metric(
        "Temperature RMSE",
        f"{rmse:.3e} °C"
    )

    col3.metric(
        "Energy Balance Error",
        f"{energy_error_percent:.3e}%"
    )

    col4.metric(
        "Mass Consistency Error",
        f"{mass_error:.3e}%"
    )

    if passed == len(tests):
        st.success(
            "All model verification tests passed."
        )
    else:
        st.error(
            "One or more model verification tests failed."
        )

    df = pd.DataFrame(tests)

    st.dataframe(
        df.style.map(
            lambda value: "color: #4ade80; font-weight: bold" if value == "PASS"
            else "color: #f87171; font-weight: bold", subset=["Status"]
        ),
        width="stretch",
        hide_index=True,
        height=285
    )

    # ==================================================
    # ANALYTICAL VS NUMERICAL SOLUTION
    # ==================================================


    st.subheader("Temperature Verification")
    st.latex(
        r"T(t)=T_\infty+\frac{I^2R}{hA_s}"
        r"\left(1-e^{-t/\tau}\right)"
    )
    left, right = st.columns(2)
    with left:
        st.subheader(
            "Analytical vs. Numerical Temperature"
        )


        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=time,
            y=numerical,
            name="Numerical Solution",
            line=dict(color="#38BDF8", width=3)
        ))

        fig.add_trace(go.Scatter(
            x=time,
            y=analytical,
            name="Analytical Solution",
            line=dict(
                color="#FBBF24",
                width=2,
                dash="dash"
            )
        ))

        fig.update_layout(
            xaxis_title="Time (s)",
            yaxis_title="Temperature (°C)",
            height=400
        )

        show_chart(fig)

    with right:
        st.subheader("Numerical Temperature Error")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=time,
            y=temperature_error,
            name="Temperature Error",
            line=dict(color="#38BDF8", width=2.5)
        ))

        fig.add_trace(go.Scatter(
            x=[time[0], time[-1]], y=[0, 0],
            name="Zero-error reference", mode="lines",
            line=dict(color="#94a3b8", dash="dash", width=2)
        ))

        fig.update_layout(
            xaxis_title="Time (s)",
            yaxis_title="Temperature Error (°C)",
            height=350
        )

        show_chart(fig)


    st.subheader("Energy Conservation")
    st.latex(
        r"E_{\mathrm{electrical}}"
        r"=\Delta U+Q_{\mathrm{loss}}"
    )
    st.latex(
        r"\varepsilon_E="
        r"E_{\mathrm{electrical}}"
        r"-\Delta U-Q_{\mathrm{loss}}"
    )
    st.write(
        "Heat loss is independently calculated by integrating "
        "the convective heat transfer rate using the "
        "trapezoidal method."
    )
    left, right = st.columns(2)
    with left:
        st.subheader("First Law of Thermodynamics")



        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=time,
            y=result["electrical_energy"],
            name="Electrical Energy Input",
            line=dict(color="#38BDF8", width=3)
        ))

        fig.add_trace(go.Scatter(
            x=time,
            y=(
                result["stored_energy"]
                + independent_heat_loss
            ),
            name="Stored Energy + Heat Loss",
            line=dict(
                color="#FBBF24",
                dash="dash",
                width=2
            )
        ))

        fig.update_layout(
            xaxis_title="Time (s)",
            yaxis_title="Energy (J)",
            height=400
        )

        show_chart(fig)

    with right:
        st.subheader("Energy Balance Residual")


        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=time,
            y=energy_residual,
            name="Energy Residual",
            line=dict(color="#34D399", width=2.5)
        ))

        fig.add_trace(go.Scatter(
            x=[time[0], time[-1]], y=[0, 0],
            name="Zero-residual reference", mode="lines",
            line=dict(color="#94a3b8", dash="dash", width=2)
        ))

        fig.update_layout(
            xaxis_title="Time (s)",
            yaxis_title="Energy Residual (J)",
            height=350
        )

        show_chart(fig)

    # ==================================================
    # MASS CONSERVATION
    # ==================================================


    st.subheader("Mass Conservation")

    st.latex(
        r"m=\rho V=\rho\frac{\pi d^2L}{4},\qquad \frac{dm}{dt}=0"
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Initial Element Mass",
        f"{p['mass'] * 1000:.4f} g"
    )

    col2.metric(
        "Final Element Mass (Model)",
        f"{p['mass'] * 1000:.4f} g"
    )

    st.write(
        "The fuse element is modeled as a closed solid system "
        "with constant mass. The simulation terminates at "
        "melting onset and does not model subsequent "
        "material loss."
    )

    # ==================================================
    # DOWNLOAD RESULTS
    # ==================================================


    st.download_button(
        label="Download Validation Results (CSV)",
        data=df.to_csv(index=False),
        file_name="FuseLab_Validation.csv",
        mime="text/csv"
    )

    st.caption(
        "The zero-current, steady-state and melting-time checks use dedicated reference currents. "
        "These tests verify mathematical and numerical "
        "consistency within the assumed lumped thermal model. "
        "They do not establish experimental accuracy or "
        "commercial fuse protection performance."
    )