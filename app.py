import streamlit as st
import numpy as np
import plotly.graph_objects as go


from live_renderer import build_live_html
import streamlit.components.v1 as components
from materials import get_material, get_material_names, MATERIAL_SOURCE_URL
from physics import simulate_fuse, time_to_melt
from controls import precise_slider
from comparison import compare_runs
from missions import mission_mode
from investigations import investigations
from validation import validation_page
from assumptions import assumptions_page
from siba_catalog import siba_catalog_page
from tcc import tcc_page
from future_outlook import show_future_outlook

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="FuseLab",
    page_icon="⚡",
    layout="wide"
)

from visual_style import apply_visual_style
apply_visual_style()

st.title("⚡ FuseLab")
st.subheader("Interactive Electrothermal Fuse Simulator")
st.caption("AME 310 | Virtual Thermodynamics Laboratory")


# ==================================================
# NAVIGATION
# ==================================================

st.sidebar.title("FuseLab")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Fuse Simulator",
        "Time-Current Curves",
        "Fuse Characteristics",
        "Mission Mode",
        "Investigations",
        "Compare Runs",
        "Validation",
        "Assumptions",
        "Applications & Future Outlook"
    ],
    key="fuselab_navigation"
)


# ==================================================
# HOME PAGE
# ==================================================

if page == "Home":

    from cad_visualization import create_cad_figure

    def navigate(destination):
        st.session_state["fuselab_navigation"] = destination

    intro, model = st.columns([3, 2])
    with intro:
        st.header("Explore the science behind electrical fuses")
        st.markdown(
            "FuseLab is an interactive virtual laboratory for investigating "
            "the transient thermal behavior of a metallic fusible element. "
            "Explore how electrical current, material, geometry and cooling influence "
            "temperature, energy storage and melting onset."
        )
        st.caption("USC Viterbi School of Engineering | AME 310")
        st.subheader("The governing physics")
        st.latex(r"mc_p\frac{dT}{dt}=I^2R-hA_s(T-T_\infty)")
        st.markdown(
            "The First Law of Thermodynamics connects electrical energy input, "
            "internal energy storage and convective heat loss."
        )
        st.button("Launch Fuse Simulator", type="primary",
                  on_click=navigate, args=("Fuse Simulator",), key="home_launch")
    with model:
        figure = create_cad_figure(temperature=25, diameter_mm=1.0, length_mm=50)
        st.plotly_chart(figure, width="stretch", key="home_cad")
        st.caption("Interactive CAD preview — drag to rotate and scroll to zoom.")

    st.divider()
    highlights = st.columns(3)
    highlights[0].metric("Laboratory pages", 10)
    highlights[1].metric("Engineering missions", 6)
    highlights[2].metric("Verification tests", 7)

    st.divider()
    st.header("Explore the laboratory")
    modules = [
        ("Fuse Simulator", "Interactive 3D simulation of temperature, melting onset and transient energy balance."),
        ("Time-Current Curves", "Explore theoretical melting-onset curves and compare them with digitized SIBA virtual pre-arcing data."),
        ("Fuse Characteristics", "Investigate published SIBA electrical and physical characteristics and rated-current heating."),
        ("Mission Mode", "Apply thermodynamic principles to six guided engineering challenges."),
        ("Investigations", "Perform scientific parameter studies and export quantitative results."),
        ("Compare Runs", "Compare two independent sets of operating conditions and their thermal responses."),
        ("Validation", "Examine analytical agreement, numerical error, energy conservation and mass consistency."),
        ("Assumptions", "Review governing equations, material properties, boundary conditions and model limitations."),
        ("Applications & Future Outlook", "Explore modern fuse applications, emerging protection technologies and future FuseLab development."),
    ]
    for i in range(0, len(modules), 2):
        columns = st.columns(2)
        for column, (name, description) in zip(columns, modules[i:i+2]):
            with column:
                with st.container(border=True):
                    st.subheader(name)
                    st.write(description)
                    st.button(f"Open {name}", key=f"home_module_{name}",
                              on_click=navigate, args=(name,))

    st.divider()
    st.subheader("Model scope")
    st.caption(
        "FuseLab uses a simplified lumped thermal model with constant material "
        "properties and terminates at melting onset. Published manufacturer data "
        "provide educational comparisons, not experimental validation of the model. "
        "Not intended for commercial fuse selection, protection coordination or "
        "prediction of total clearing time."
    )


# ==================================================
# FUSE SIMULATOR
# ==================================================

elif page == "Fuse Simulator":

    st.header("Fuse Simulator")
    st.markdown("""<style>
    .block-container {padding-top: 1.5rem !important;}
    [data-testid="stVerticalBlock"] {gap: .55rem;}
    .fl-metrics {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}
    .fl-card {background:#1E293B;border:1px solid #334155;border-radius:8px;padding:10px;min-width:0;}
    .fl-card span {display:block;font-size:13px;color:#CBD5E1;line-height:1.25;}
    .fl-card strong {display:block;font-size:clamp(16px,1.5vw,24px);line-height:1.3;margin-top:5px;overflow-wrap:anywhere;}
    .fl-card:first-child strong {color:#FB923C;}
    .fl-card:nth-child(2) strong {color:#38BDF8;}
    </style>""", unsafe_allow_html=True)

    controls, display = st.columns([1, 3])

    state = st.session_state
    if "browser_result" not in state:
        state.browser_result = None
    locked = state.browser_result is not None

    with controls:

        st.subheader("Element Material")
        if locked:
            material = state.browser_result["properties"].get("material", "Copper")
            state["sim_material"] = material
        material = st.selectbox("Material", get_material_names(), key="sim_material", disabled=locked)
        mat = get_material(material)
        with st.expander("Material properties and reference"):
            st.write(f"Density: {mat['density']:,} kg/m³")
            st.write(f"Specific heat: {mat['cp']} J/(kg·K)")
            st.write(f"Resistivity: {mat['resistivity']:.3e} Ω·m")
            st.write(f"Melting point: {mat['melting_temp']:.2f} °C")
            st.caption(f"[Material reference (NIST, Table 2.2.5)]({MATERIAL_SOURCE_URL})")
        st.subheader("Operating Conditions")

        current = precise_slider(
            "Applied Current (A)", 0, 1000, 60,
            key="sim_current", disabled=locked
        )

        ambient = precise_slider(
            "Ambient Temperature (°C)", -40, 150, 25,
            key="sim_ambient", disabled=locked
        )

        duration = precise_slider(
            "Simulation Duration (s)", 1, 600, 60,
            key="sim_duration", disabled=locked
        )

        st.subheader("Fuse Geometry")

        diameter = precise_slider(
            "Element Diameter (mm)", 0.1, 5.0, 1.0, 0.05,
            key="sim_diameter", disabled=locked
        )

        length = precise_slider(
            "Element Length (mm)", 10, 200, 50,
            key="sim_length", disabled=locked
        )

        h = precise_slider(
            "Heat Transfer Coefficient (W/m²K)", 5, 500, 50,
            key="sim_h", disabled=locked
        )

        st.caption("Set inputs, prepare the run, then press Start in the viewer.")
        if st.button("Prepare simulation", disabled=locked):
            state.browser_result = simulate_fuse(
                current=current, ambient=ambient, duration=duration,
                diameter=diameter / 1000, length=length / 1000, h=h, material=material
            )
            state.browser_geometry = (diameter, length)
            st.rerun()
        if st.button("Change operating conditions", disabled=not locked):
            state.browser_result = None
            state.pop("browser_geometry", None)
            st.rerun()

    with display:
        st.subheader("Live Fuse Visualization")
        result = state.browser_result
        if result is None:
            st.info("Configure inputs and prepare the simulation.")
            from cad_visualization import create_cad_figure
            from physics import fuse_properties
            props = fuse_properties(diameter=diameter/1000, length=length/1000, h=h, material=material)
            metrics_col, cad_col = st.columns([1, 1])
            with metrics_col:
                cards = [("Element temperature", f"{ambient:.1f} °C"), ("Elapsed time", "0 s"), ("Pre-melt heating power", f"{current**2 * props['resistance']:.2f} W"), ("Electrical resistance", f"{1000*props['resistance']:.3f} mΩ"), ("Thermal time constant", f"{props['tau']:.2f} s"), ("Stored thermal energy", "0 J"), ("Convective heat loss", "0 J"), ("Melting threshold", f"{mat['melting_temp']:.2f} °C")]
                st.markdown('<div class="fl-metrics">' + ''.join(f'<div class="fl-card"><span>{label}</span><strong>{value}</strong></div>' for label, value in cards) + '</div>', unsafe_allow_html=True)
            with cad_col:
                preview = create_cad_figure(temperature=ambient, diameter_mm=diameter, length_mm=length, material=material, melting_temp=mat["melting_temp"], ambient=ambient)
                st.plotly_chart(preview, width="stretch", key="preview")
        else:
            run_diameter, run_length = state.get("browser_geometry", (diameter, length))
            components.html(build_live_html(result["time"], result["temperature"],
                                            melted=result["melted"], result=result,
                                            diameter_mm=run_diameter, length_mm=run_length),
                            height=1550, scrolling=False)
        st.caption("Educational lumped thermal model. CAD element dimensions follow the selected inputs; housing length adjusts for visualization. Spark and separation are illustrative, not a commercial fuse protection model.")


# ==================================================
# TIME-CURRENT CHARACTERISTIC CURVES
# ==================================================

elif page == "Time-Current Curves":
    tcc_page()


# ==================================================
# REMAINING PAGES
# ==================================================

elif page == "Fuse Characteristics":
    siba_catalog_page()

elif page == "Compare Runs":
    compare_runs()

elif page == "Mission Mode":
    mission_mode()

elif page == "Investigations":
    investigations()

elif page == "Validation":
    validation_page()

elif page == "Assumptions":
    assumptions_page()

elif page == "Applications & Future Outlook":
    show_future_outlook()

else:
    st.header(page)
    st.info("Under development.")