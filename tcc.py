import streamlit as st
from controls import persistent_widget
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from visual_style import style_2d_chart
from pathlib import Path
from physics import time_to_melt
from materials import get_material_names, MATERIAL_SOURCE_URL

DATA = Path(__file__).with_name("siba_tcc_data.csv")


COLORS = ["#38BDF8", "#FBBF24", "#34D399", "#A78BFA", "#FB7185", "#60A5FA", "#F97316"]

def style_curve(fig, title):
    return style_2d_chart(fig, height=560, title=title, legend_rows=3)


def theoretical_page():

    st.subheader("Theoretical melting onset")

    st.write(
        "Investigate the relationship between applied "
        "current and predicted time to melting onset."
    )

    controls, chart = st.columns([1, 3], gap="large")
    with controls:
        st.markdown("**Curve parameters**")
        ambient = persistent_widget(st.slider, 
            "Ambient Temperature (°C)", 0, 80, 25, key="tcc_20")

        h = persistent_widget(st.slider, 
            "Heat Transfer Coefficient (W/m²K)",
            10, 200, 50, key="tcc_24")

        mode = persistent_widget(st.radio, "Compare by", ["Element diameter", "Element material"], horizontal=True, key="tcc_33")
        if mode == "Element diameter":
            material = persistent_widget(st.selectbox, "Element material", get_material_names(), key="tcc_material")
            cases = [(material, d) for d in [0.5, 1.0, 1.5, 2.0]]
        else:
            diameter = persistent_widget(st.number_input, "Fixed element diameter (mm)", 0.5, 3.0, 1.0, 0.05, key="tcc_38")
            selected = persistent_widget(st.multiselect, "Materials", get_material_names(), default=get_material_names(), key="tcc_39")
            cases = [(m, diameter) for m in selected]
        st.markdown(f"[Material reference (NIST, Table 2.2.5)]({MATERIAL_SOURCE_URL})")
        st.caption("Fixed element length: 50 mm")
    currents = np.logspace(0, 4, 1000)
    fig = go.Figure()
    for material, diameter in cases:
        times = np.array([time_to_melt(current=i, ambient=ambient,
                         diameter=diameter / 1000, h=h, material=material) for i in currents])
        valid = np.isfinite(times) & (times > 0)
        fig.add_trace(go.Scatter(x=currents[valid], y=times[valid],
                      name=f"{material} — {diameter:g} mm", mode="lines"))
    chart.caption("Only finite positive melting times are plotted. Length is fixed at the model default (50 mm).")

    fig.update_layout(
        title="Theoretical Time-Current Curves",
        xaxis_title="Current (A)",
        yaxis_title="Time to Melting Onset (s)",
        xaxis_type="log",
        yaxis_type="log",
        template="plotly_dark",
        height=650
    )

    style_curve(fig, "Theoretical Time-Current Curves")
    chart.plotly_chart(fig, width="stretch", theme=None)

    st.warning(
        "These curves represent theoretical melting "
        "onset, not manufacturer total clearing times."
    )



def manufacturer_page():
    st.subheader("Published average melting characteristics")
    st.caption("SIBA HHD-BVT, printed catalog p. 158, graph H00213-33_0; 3033711 family. Approximate manually digitized points, not certified curve data.")
    st.write("Application: Potential transformer | Rated voltage: 38.5 kV | Current-limiting, back-up")
    data = pd.read_csv(DATA)
    ratings = sorted(data.rated_current_A.unique())
    controls, chart = st.columns([1, 3], gap="large")
    with controls:
        st.markdown("**Reference curve inputs**")
        selected = persistent_widget(st.multiselect, "Rated currents (A)", ratings, default=[0.5, 5.0], key="tcc_75")
        current = persistent_widget(st.number_input, "Prospective RMS current (A)", min_value=0.001, value=10.0, format="%.3f", key="tcc_76")
    fig = go.Figure()
    results = []
    for rating in selected:
        color = COLORS[ratings.index(rating) % len(COLORS)]
        d = data[data.rated_current_A == rating].sort_values("prospective_current_A")
        x = d.prospective_current_A.to_numpy(); y = d.virtual_pre_arcing_time_s.to_numpy()
        fig.add_trace(go.Scatter(x=x,y=y,mode="lines+markers",name=f"{rating:g} A rated",line=dict(color=color)))
        if x[0] <= current <= x[-1]:
            t = 10**np.interp(np.log10(current),np.log10(x),np.log10(y))
            results.append([rating, f"{t:.3g}"])
            fig.add_trace(go.Scatter(x=[current],y=[t],mode="markers",marker=dict(size=11,symbol="diamond",color=color),showlegend=False))
        else:
            results.append([rating,"Outside digitized range"])
    fig.add_vline(x=current, line_dash="dot", line_color="#CBD5E1", line_width=2, showlegend=True, name=f"Selected RMS current ({current:.3f} A)")
    fig.update_layout(xaxis_type="log",yaxis_type="log",xaxis_title="Prospective RMS current (A)",yaxis_title="Virtual pre-arcing time (s)",height=650,template="plotly_dark")
    style_curve(fig, "SIBA Virtual Pre-arcing Characteristics")
    chart.plotly_chart(fig, width="stretch", theme=None)
    controls.markdown("**Interpolated results**")
    controls.dataframe(pd.DataFrame(results,columns=["Rated current (A)","Estimated virtual pre-arcing time (s)"]),hide_index=True)
    st.caption("Log-log interpolation between approximate source points only. No extrapolation. Lines bridge sampled points and do not reproduce the original dashed/solid conventions.")
    controls.download_button("Download digitized reference points", DATA.read_bytes(), "siba_tcc_data.csv", "text/csv")
    st.warning("Educational reference only. Not total clearing time or suitable for protection coordination or field selection.")

def model_comparison_page():
    st.subheader("Comparing model and published behavior")
    st.caption("38.5 kV potential transformer, current-limiting back-up fuse | SIBA HHD-BVT reference")
    data = pd.read_csv(DATA)
    controls, chart = st.columns([1, 3], gap="large")
    with controls:
        st.markdown("**Comparison inputs**")
        rating = persistent_widget(st.selectbox, "Reference fuse rated current (A)", sorted(data.rated_current_A.unique()), key="mc_rating")
        d = data[data.rated_current_A == rating].sort_values("prospective_current_A")
        x = d.prospective_current_A.to_numpy()
        y = d.virtual_pre_arcing_time_s.to_numpy()
        st.write("Choose hypothetical element properties. These are not manufacturer dimensions or materials.")
        material = persistent_widget(st.selectbox, "Hypothetical element material", get_material_names(), key="mc_material")
        st.markdown(f"[Material reference (NIST, Table 2.2.5)]({MATERIAL_SOURCE_URL})")
        diameter = persistent_widget(st.number_input, "Hypothetical diameter (mm)", 0.01, 5.0, 0.10, 0.01, key="mc_d")
        ambient = persistent_widget(st.number_input, "Ambient temperature (°C)", 0.0, 80.0, 25.0, key="mc_t")
        h = persistent_widget(st.number_input, "Cooling coefficient (W/m²K)", 5.0, 500.0, 50.0, key="mc_h")
        current = persistent_widget(st.number_input, "Comparison current (A)", min_value=0.001, value=5.0, format="%.3f", key="mc_i")
    def predict(i):
        return time_to_melt(i, ambient=ambient, diameter=diameter/1000, h=h, material=material)
    currents = np.geomspace(min(x[0], current), max(x[-1], current), 500)
    times = np.array([predict(i) for i in currents])
    valid = np.isfinite(times) & (times > 0)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines+markers", name="Published virtual pre-arcing (digitized)", line=dict(color=COLORS[0])))
    fig.add_trace(go.Scatter(x=currents[valid], y=times[valid], mode="lines", name=f"Hypothetical {material} melting onset", line=dict(color=COLORS[1], dash="dash")))
    fig.add_vline(x=current, line_dash="dot", line_color="#CBD5E1", line_width=2, showlegend=True, name=f"Comparison current ({current:.3f} A)")
    fig.update_layout(xaxis_type="log", yaxis_type="log", xaxis_title="Current magnitude (A)", yaxis_title="Time (s)", template="plotly_dark", height=600)
    style_curve(fig, "Model vs. Published Behavior")
    chart.plotly_chart(fig, width="stretch", theme=None)
    t_model = predict(current)
    t_ref = 10**np.interp(np.log10(current), np.log10(x), np.log10(y)) if x[0] <= current <= x[-1] else None
    a,b = chart.columns(2)
    a.metric("Theoretical melting onset", f"{t_model:.4g} s" if np.isfinite(t_model) else "No melting predicted")
    b.metric("Published virtual pre-arcing estimate", f"{t_ref:.4g} s" if t_ref is not None else "Outside digitized range")
    st.caption("The model assumes constant applied current; the reference uses prospective RMS current. Equal numerical currents do not imply identical current waveforms or energy deposition. No extrapolation of published data.")
    st.subheader("Rated-current heating investigation")
    # SIBA printed catalog p. 156, without striker; resistance in ohms.
    reference = {0.5:(64.8,23), 1.0:(10.2,14), 2.0:(4.5,25), 2.5:(3.05,27), 3.15:(2.15,30), 4.0:(1.55,35), 5.0:(1.25,44)}
    resistance, power = reference[float(rating)]
    cold_power = rating**2 * resistance
    effective = power / rating**2
    st.latex(r"P_{cold}=I_n^2R_{cold},\qquad R_{eff}=P_{rated}/I_n^2")
    a,b,c = st.columns(3)
    a.metric("Cold-resistance heating", f"{cold_power:.3f} W")
    b.metric("Catalog rated power loss", f"{power:g} W")
    c.metric("Effective operating resistance", f"{effective:.3f} Ω", f"{(effective/resistance-1)*100:.1f}% vs cold", delta_color="off")
    st.caption("Source: SIBA printed catalog p. 156. Effective resistance is an assembly-level equivalent inferred from rated power loss, not a measured hot element resistance or temperature.")
    st.warning("Educational comparison only. Unknown internal geometry, material, cooling, and arcing behavior prevent product-specific validation. Published virtual pre-arcing time is not total clearing time. Not for protection coordination or field selection.")


def tcc_page():
    st.header("Time-Current Characteristics")
    theory, manufacturer, comparison = st.tabs(["Theoretical curves", "Manufacturer curves", "Model comparison"])
    with theory:
        theoretical_page()
    with manufacturer:
        manufacturer_page()
    with comparison:
        model_comparison_page()
