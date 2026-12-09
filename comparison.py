
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from visual_style import style_2d_chart

from controls import precise_slider
from physics import simulate_fuse
from materials import get_material_names, get_material, MATERIAL_SOURCE_URL
from cad_visualization import create_cad_figure


# ==================================================
# CASE CONFIGURATION
# ==================================================

def configure_case(name, default_current):


    material = st.selectbox("Element material", get_material_names(), key=f"compare_material_{name}")
    st.caption(f"Melting threshold: {get_material(material)['melting_temp']:.2f} °C")

    current = precise_slider(
        "Applied Current (A)",
        0, 200, default_current,
        key=f"compare_current_{name}"
    )

    ambient = precise_slider(
        "Ambient Temperature (°C)",
        -20, 120, 25,
        key=f"compare_ambient_{name}"
    )

    diameter = precise_slider(
        "Element Diameter (mm)",
        0.5, 3.0, 1.0, 0.05,
        key=f"compare_diameter_{name}"
    )

    length = precise_slider(
        "Element Length (mm)",
        10, 100, 50,
        key=f"compare_length_{name}"
    )

    h = precise_slider(
        "Heat Transfer Coefficient (W/m²K)",
        10, 200, 50,
        key=f"compare_h_{name}"
    )

    return {
        "material": material,
        "current": current,
        "ambient": ambient,
        "diameter": diameter / 1000,
        "length": length / 1000,
        "h": h
    }


# ==================================================
# INDIVIDUAL CASE RESULTS
# ==================================================

def display_case(result, settings, case_name):

    temperature = result["temperature"][-1]
    elapsed_time = result["time"][-1]

    fig = create_cad_figure(
        temperature=float(temperature),
        material=settings["material"],
        ambient=settings["ambient"],
        melting_temp=result["properties"]["melting_temp"],
        separated=bool(result["melted"]),
        diameter_mm=settings["diameter"] * 1000,
        length_mm=settings["length"] * 1000
    )
    fig.update_layout(height=420)

    st.plotly_chart(fig, width="stretch", key=f"comparison_cad_{case_name}")
    st.caption(f"Final simulated state at {elapsed_time:.3f} s")

    st.metric(
        "Final Temperature",
        f"{temperature:.1f} °C"
    )

    if result["melted"]:
        st.error(
            f"Melting onset at {elapsed_time:.3f} s"
        )
    else:
        st.success("Melting onset not reached")


# ==================================================
# COMPARISON PAGE
# ==================================================

def compare_runs():

    st.header("Compare Fuse Performance")

    st.write(
        "Configure two independent fuse elements "
        "and compare their transient thermal behavior."
    )

    duration = precise_slider(
        "Simulation Duration (s)",
        1, 120, 60,
        key="comparison_duration"
    )

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Case A")
        inputs_a, visual_a = st.columns([1, 1.2])
        with inputs_a:
            settings_a = configure_case("A", 60)
        result_a = simulate_fuse(duration=duration, **settings_a)
        with visual_a:
            display_case(result_a, settings_a, "A")
    with col_b:
        st.subheader("Case B")
        inputs_b, visual_b = st.columns([1, 1.2])
        with inputs_b:
            settings_b = configure_case("B", 150)
        result_b = simulate_fuse(duration=duration, **settings_b)
        with visual_b:
            display_case(result_b, settings_b, "B")

    temp_col, energy_col = st.columns(2)

    # ==============================================
    # TEMPERATURE COMPARISON
    # ==============================================

    temp_col.subheader("Transient Temperature Comparison")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=result_a["time"],
        y=result_a["temperature"],
        name=f"Case A — {settings_a['material']}",
        line=dict(color="#38BDF8", width=3)
    ))

    fig.add_trace(go.Scatter(
        x=result_b["time"],
        y=result_b["temperature"],
        name=f"Case B — {settings_b['material']}",
        line=dict(color="#FBBF24", width=3)
    ))

    for name, settings, color in [("A", settings_a, "#38BDF8"), ("B", settings_b, "#FBBF24")]:
        if name == "B" and settings_a["material"] == settings_b["material"]:
            continue
        material = settings["material"]
        threshold = get_material(material)["melting_temp"]
        shared = settings_a["material"] == settings_b["material"]
        fig.add_trace(go.Scatter(x=[0, duration], y=[threshold, threshold],
            mode="lines", name=f"{material} melting threshold" if shared else f"Case {name} melting threshold",
            line=dict(color="#ef6464" if shared else color, dash="dot", width=2)))

    fig.update_layout(
        xaxis_title="Time (s)",
        yaxis_title="Temperature (°C)",
        height=390, font=dict(size=14),
        margin=dict(l=55, r=15, t=20, b=100),
        legend=dict(orientation="h", x=0, y=-0.23, font=dict(size=12)),
        xaxis=dict(tickfont=dict(size=13), title_font=dict(size=15)),
        yaxis=dict(tickfont=dict(size=13), title_font=dict(size=15))
    )

    temp_col.plotly_chart(style_2d_chart(fig, height=420, legend_rows=3), width="stretch", theme=None)

    # ==============================================
    # ENERGY COMPARISON
    # ==============================================

    energy_col.subheader("Transient Energy Comparison")

    energy_fig = go.Figure()

    for name, result, color in [
        ("Case A", result_a, "#38BDF8"),
        ("Case B", result_b, "#FBBF24")
    ]:

        energy_fig.add_trace(go.Scatter(
            x=result["time"],
            y=result["electrical_energy"],
            name=f"{name} - Electrical Input",
            line=dict(color=color, width=3)
        ))

        energy_fig.add_trace(go.Scatter(
            x=result["time"],
            y=result["stored_energy"],
            name=f"{name} - Stored Energy",
            line=dict(color=color, dash="dash")
        ))

        energy_fig.add_trace(go.Scatter(
            x=result["time"],
            y=result["heat_loss"],
            name=f"{name} - Heat Loss",
            line=dict(color=color, dash="dot")
        ))

    energy_fig.update_layout(
        xaxis_title="Time (s)",
        yaxis_title="Energy (J)",
        height=390, font=dict(size=14),
        margin=dict(l=55, r=15, t=20, b=100),
        legend=dict(orientation="h", x=0, y=-0.23, font=dict(size=12)),
        xaxis=dict(tickfont=dict(size=13), title_font=dict(size=15)),
        yaxis=dict(tickfont=dict(size=13), title_font=dict(size=15))
    )

    energy_col.plotly_chart(style_2d_chart(energy_fig, height=420, legend_rows=3), width="stretch", theme=None)

    # ==============================================
    # QUANTITATIVE COMPARISON
    # ==============================================

    table_header, download_col = st.columns([2, 1])
    table_header.subheader("Quantitative Comparison")
    st.markdown(f"[Material reference (NIST, Table 2.2.5)]({MATERIAL_SOURCE_URL})")

    def summarize(result, settings):

        p = result["properties"]

        return [
            settings["material"],
            p["density"], p["cp"], f"{p['resistivity']:.3e}", p["melting_temp"],
            settings["current"],
            settings["ambient"],
            settings["diameter"] * 1000,
            settings["length"] * 1000,
            settings["h"],
            duration,
            round(float(result["time"][-1]), 6),
            f"{p['mass'] * 1000:.4f}",
            f"{p['resistance'] * 1000:.3f}",
            f"{result['power']:.2f}",
            f"{p['tau']:.3f}",
            f"{result['temperature'][-1]:.2f}",
            f"{result['electrical_energy'][-1]:.2f}",
            f"{result['stored_energy'][-1]:.2f}",
            f"{result['heat_loss'][-1]:.2f}",
            (
                f"{result['time'][-1]:.3f}"
                if result["melted"]
                else "Not reached"
            )
        ]

    table = pd.DataFrame({
        "Parameter": [
            "Material", "Density (kg/m³)", "Specific heat (J/kg·K)",
            "Resistivity (Ω·m)", "Melting threshold (°C)",
            "Applied Current (A)",
            "Ambient Temperature (°C)",
            "Element Diameter (mm)",
            "Element Length (mm)",
            "Heat Transfer Coefficient (W/m²K)",
            "Requested Duration (s)",
            "Final Simulated Time (s)",
            "Element Mass (g)",
            "Resistance (mΩ)",
            "Heating Power (W)",
            "Time Constant (s)",
            "Final Temperature (°C)",
            "Electrical Energy Input (J)",
            "Stored Thermal Energy (J)",
            "Heat Lost (J)",
            "Melting Onset Time (s)"
        ],
        "Case A": summarize(result_a, settings_a),
        "Case B": summarize(result_b, settings_b)
    })

    table = table.astype(str)

    st.dataframe(
        table,
        width="stretch",
        hide_index=True
    )

    download_col.download_button(
        "Download Comparison Results (CSV)",
        data=table.to_csv(index=False).encode("utf-8-sig"),
        file_name="fuselab_comparison.csv",
        mime="text/csv",
        key="compare_csv_download"
    )

    st.caption(
        "Educational lumped thermal model. "
        "Melting onset does not represent total clearing time. "
        "Final energy values may correspond to different "
        "elapsed times if one element reaches melting onset."
    )
