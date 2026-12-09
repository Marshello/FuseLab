import streamlit as st
from controls import persistent_widget
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from visual_style import style_2d_chart

from physics import simulate_fuse
from materials import get_material_names, get_material, MATERIAL_SOURCE_URL


# ==================================================
# SCIENTIFIC INVESTIGATIONS
# ==================================================

def investigations():

    st.header("Scientific Investigations")

    st.write(
        "Investigate the effects of individual physical "
        "parameters on fuse thermal behavior."
    )

    studies = {
        "1. Effect of Applied Current": {
            "parameter": "current",
            "label": "Applied Current (A)",
            "values": np.linspace(0, 200, 41),
            "equation": r"P = I^2R",
            "explanation": (
                "Electrical heating increases with the "
                "square of the applied current."
            )
        },

        "2. Effect of Element Diameter": {
            "parameter": "diameter",
            "label": "Element Diameter (mm)",
            "values": np.linspace(0.5, 2, 31),
            "equation": r"R = \frac{4\rho_e L}{\pi d^2}",
            "explanation": (
                "Increasing diameter reduces electrical "
                "resistance and increases thermal mass."
            )
        },

        "3. Effect of Convective Cooling": {
            "parameter": "h",
            "label": "Heat Transfer Coefficient (W/m²K)",
            "values": np.linspace(10, 200, 39),
            "equation": r"\dot{Q} = hA_s(T-T_\infty)",
            "explanation": (
                "Increasing the heat transfer coefficient "
                "increases heat rejection to the environment."
            )
        },

        "4. Effect of Ambient Temperature": {
            "parameter": "ambient",
            "label": "Ambient Temperature (°C)",
            "values": np.linspace(0, 80, 41),
            "equation": r"T_{ss}=T_\infty+\frac{I^2R}{hA_s}",
            "explanation": (
                "Increasing ambient temperature increases "
                "the absolute element temperature and "
                "reduces the margin to melting."
            )
        },

        "5. Effect of Element Length": {
            "parameter": "length",
            "label": "Element Length (mm)",
            "values": np.linspace(10, 100, 46),
            "equation": (
                r"\frac{dT}{dt}="
                r"\frac{I^2\rho_e/A_c"
                r"-h\pi d(T-T_\infty)}"
                r"{\rho_m A_c c_p}"
            ),
            "explanation": (
                "Length cancels from the governing thermal "
                "equation because resistance, mass, and "
                "lateral surface area are all proportional "
                "to element length."
            )
        },
        "6. Effect of Element Material": {
            "parameter": "material",
            "label": "Element Material",
            "values": get_material_names(),
            "equation": r"\rho_m V c_p \frac{dT}{dt}=I^2\frac{\rho_e L}{A_c}-hA_s(T-T_\infty)",
            "explanation": "Material changes electrical resistance, thermal capacity and melting threshold simultaneously. Geometry and operating conditions remain fixed."
        }
    }

    selected = persistent_widget(st.selectbox, 
        "Select an Investigation",
        list(studies.keys()), key="investigations_87")

    study = studies[selected]

    controls_col, analysis_col = st.columns([1, 2.35], gap="medium")

    with controls_col:
        st.subheader("Baseline Conditions")

        baseline = {
            "current": 60.0,
            "ambient": 25.0,
            "diameter": 1.0,
            "length": 50.0,
            "h": 50.0
        }

        labels = {
            "current": "Applied Current (A)",
            "ambient": "Ambient Temperature (°C)",
            "diameter": "Element Diameter (mm)",
            "length": "Element Length (mm)",
            "h": "Heat Transfer Coefficient (W/m²K)"
        }

        limits = {
            "current": (0.0, 200.0),
            "ambient": (0.0, 80.0),
            "diameter": (0.5, 2.0),
            "length": (10.0, 100.0),
            "h": (10.0, 200.0)
        }

        cols = st.columns(2, gap="small")

        index = 0

        for parameter in baseline:

            if parameter != study["parameter"]:

                with cols[index % 2]:

                    baseline[parameter] = persistent_widget(st.number_input, 
                        labels[parameter],
                        min_value=limits[parameter][0],
                        max_value=limits[parameter][1],
                        value=baseline[parameter],
                        key=f"investigation_{selected}_{parameter}"
                    )

                index += 1

        material_study = study["parameter"] == "material"
        material = "Copper"
        if not material_study:
            material = persistent_widget(st.selectbox, "Element Material", get_material_names(), key=f"investigation_material_{selected}")
        st.markdown(f"[Material reference (NIST, Table 2.2.5)]({MATERIAL_SOURCE_URL})")

        duration = persistent_widget(st.number_input, 
            "Simulation Duration (s)",
            min_value=1,
            max_value=300,
            value=60, key="investigations_152")

        st.caption(
            f"Independent variable: {study['label']}. "
            "All other parameters are held constant."
        )

    # ==================================================
    # PARAMETRIC SWEEP
    # ==================================================

    results = []

    for value in study["values"]:

        parameters = baseline.copy()

        if not material_study:
            parameters[study["parameter"]] = float(value)
        run_material = value if material_study else material

        result = simulate_fuse(
            current=parameters["current"],
            ambient=parameters["ambient"],
            duration=duration,
            diameter=parameters["diameter"] / 1000,
            length=parameters["length"] / 1000,
            material=run_material,
            h=parameters["h"]
        )

        maximum_temperature = float(
            np.max(result["temperature"])
        )

        melting_time = None

        if result["melted"]:

            melting_time = float(result["time"][-1])

        results.append({
            study["label"]: value if material_study else float(value),
            "Maximum Temperature (°C)": maximum_temperature,
            "Melting Onset Time (s)": melting_time,
            "Melting Threshold (°C)": result["properties"]["melting_temp"],
            "Resistance (mΩ)": result["properties"]["resistance"] * 1000,
            "Heating Power (W)": result["power"],
            "Thermal Time Constant (s)": result["properties"]["tau"],
            "Outcome": "Melting onset" if result["melted"] else "Not reached"
        })

    df = pd.DataFrame(results)

    with analysis_col:
        st.subheader("Governing Physics")
        st.latex(study["equation"])
        st.caption(study["explanation"])
        st.subheader("Quantitative Results")
        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Conditions Tested",
            len(df)
        )

        c2.metric(
            "Melting Events",
            int(df["Melting Onset Time (s)"].notna().sum())
        )

        c3.metric(
            "Highest Temperature",
            f"{df['Maximum Temperature (°C)'].max():.1f} °C"
        )

        temp_col, melt_col = st.columns(2, gap="small")
        with temp_col:
            st.subheader("Maximum Temperature")

            fig = go.Figure()

            if material_study:
                for outcome, label, color in [
                    ("Not reached", "No melting onset", "#38BDF8"),
                    ("Melting onset", "Melting onset reached", "#FBBF24"),
                ]:
                    subset = df[df["Outcome"] == outcome]
                    fig.add_bar(
                        x=subset[study["label"]],
                        y=subset["Maximum Temperature (°C)"],
                        name=label, marker_color=color,
                    )
                fig.update_layout(barmode="overlay")
                fig.update_xaxes(categoryorder="array", categoryarray=df[study["label"]].tolist())
                fig.add_scatter(x=df[study["label"]], y=df["Melting Threshold (°C)"], mode="markers", name="Material melting threshold", marker=dict(symbol="diamond", size=11, color="#EF6464"))
            else:
                fig.add_trace(
                    go.Scatter(
                        x=df[study["label"]],
                        y=df["Maximum Temperature (°C)"].round(6),
                        mode="lines+markers",
                        name="Maximum Temperature",
                        line=dict(color="#38BDF8", width=3)
                    )
                )

                fig.add_trace(go.Scatter(
                    x=df[study["label"]],
                    y=[get_material(material)["melting_temp"]] * len(df),
                    mode="lines",
                    name=f"{material} melting threshold",
                    line=dict(color="#EF6464", dash="dot", width=2),
                    hoverinfo="skip"
                ))

            fig.update_layout(
                xaxis_title=study["label"],
                yaxis_title="Temperature (°C)",
                height=340,
                font=dict(size=15),
                margin=dict(l=12, r=12, t=24, b=85),
                showlegend=True,
                legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.28, yanchor="top", font=dict(size=12)),
                xaxis=dict(tickfont=dict(size=13), automargin=True),
                yaxis=dict(tickfont=dict(size=13), automargin=True)
            )

            if study["parameter"] == "length":
                center = df["Maximum Temperature (°C)"].mean()
                fig.update_yaxes(range=[max(0, center - 1), center + 1], tickformat=".1f")
            st.plotly_chart(style_2d_chart(fig, height=400), width="stretch", theme=None)

        with melt_col:
            st.subheader("Melting Onset Time")

            if df["Melting Onset Time (s)"].notna().any():

                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=df[study["label"]],
                        y=df["Melting Onset Time (s)"].round(6),
                        mode="markers" if material_study else "lines+markers",
                        name="Melting Onset Time",
                        line=dict(color="#38BDF8", width=3),
                        connectgaps=False
                    )
                )

                fig.update_layout(
                    xaxis_title=study["label"],
                    yaxis_title="Melting Onset Time (s)",
                    height=340,
                    font=dict(size=15),
                    margin=dict(l=12, r=12, t=24, b=85),
                    showlegend=True,
                    legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.28, yanchor="top", font=dict(size=12)),
                    xaxis=dict(tickfont=dict(size=13), automargin=True),
                    yaxis=dict(tickfont=dict(size=13), automargin=True)
                )

                if study["parameter"] == "length":
                    center = df["Melting Onset Time (s)"].mean()
                    fig.update_yaxes(range=[max(0, center - 0.5), center + 0.5], tickformat=".2f")
                if material_study:
                    fig.update_xaxes(categoryorder="array", categoryarray=df[study["label"]].tolist())
                st.plotly_chart(style_2d_chart(fig, height=400), width="stretch", theme=None)
                if material_study:
                    st.caption("Materials without markers did not reach melting onset within the selected duration.")

            else:

                st.info(
                    "None of the tested conditions reached "
                    "melting onset within the simulation duration."
                )

        st.caption("Runs terminate at melting onset or the selected duration. "
                   "Temperatures at the melting threshold do not describe post-melt behavior.")

    heading_col, download_col = st.columns([2, 1])
    with heading_col:
        st.subheader("Detailed Investigation Data")
    with download_col:
        st.download_button(
            "Download Investigation Data (CSV)",
            data=df.to_csv(index=False),
            file_name="fuse_investigation.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.dataframe(df.round(3), width="stretch", hide_index=True, height=300)

    st.caption(
        "Educational lumped thermal model. "
        "Melting onset does not represent total clearing time. "
        "Blank melting times indicate that melting onset "
        "was not reached within the selected duration."
    )