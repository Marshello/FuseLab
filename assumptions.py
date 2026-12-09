import streamlit as st
import pandas as pd
from materials import MATERIALS, MATERIAL_SOURCE, MATERIAL_SOURCE_URL


def assumptions_page():
    st.header("Model Assumptions and Limitations")
    st.write("Engineering reference for the FuseLab electrothermal model.")
    st.caption("Educational model • Closed solid system • Simulation ends at melting onset")
    tabs = st.tabs(["Governing Physics", "Materials & Geometry", "Model Assumptions", "Numerical Method", "Limitations"])

    with tabs[0]:
        st.subheader("Thermodynamic System")

        st.write(
            "The selected metallic fuse element is modeled as a closed "
            "thermodynamic system. Electrical energy enters "
            "the system through resistive heating, while "
            "thermal energy leaves through convection."
        )

        st.markdown("""
        - **System:** Selected metallic fuse element
        - **Surroundings:** Ambient environment
        - **Energy input:** Electrical resistive heating
        - **Energy output:** Convective heat transfer
        - **Energy storage:** Internal thermal energy
        - **Mass transfer:** None before melting onset
        """)

        st.latex(
            r"\frac{dm}{dt}=0"
        )
        st.markdown("**Energy transfer across the system boundary**")
        left, middle, right = st.columns([1, 1.2, 1])
        with left:
            st.markdown("**Electrical input →**")
            st.latex(r"I^2R")
        with middle:
            with st.container(border=True):
                st.markdown("**Metallic fuse element**")
                st.latex(r"mc_p\,dT/dt")
                st.caption("Closed system: no mass transfer")
        with right:
            st.markdown("**→ Convective loss**")
            st.latex(r"hA_s(T-T_\infty)")


        st.subheader("Governing Equations")

        cols = st.columns(2)

        with cols[0]:
            st.markdown("**First Law of Thermodynamics**")

            st.latex(
                r"\frac{dU}{dt}="
                r"\dot{W}_{\mathrm{electrical}}"
                r"-\dot{Q}_{\mathrm{loss}}"
            )

        with cols[1]:
            st.markdown("**Electrical Resistive Heating**")

            st.latex(
                r"\dot{W}_{\mathrm{electrical}}=I^2R"
            )

        cols = st.columns(2)

        with cols[0]:
            st.markdown("**Electrical Resistance**")

            st.latex(
                r"R=\rho_e\frac{L}{A_c}"
            )

        with cols[1]:
            st.markdown("**Convective Heat Transfer**")

            st.latex(
                r"\dot{Q}_{\mathrm{loss}}="
                r"hA_s(T-T_\infty)"
            )

        cols = st.columns(2)

        with cols[0]:
            st.markdown("**Internal Energy Storage**")

            st.latex(
                r"\frac{dU}{dt}=mc_p\frac{dT}{dt}"
            )

        st.markdown("**Governing Differential Equation**")

        st.latex(
            r"\boxed{mc_p\frac{dT}{dt}="
            r"I^2R-hA_s(T-T_\infty)}"
        )

        st.write(
            "The transient temperature is determined by "
            "the competition between electrical heating, "
            "thermal energy storage, and heat rejection "
            "to the environment."
        )

        st.subheader("Analytical Solution")

        cols = st.columns(2)

        with cols[0]:
            st.markdown("**Thermal Time Constant**")

            st.latex(
                r"\tau=\frac{mc_p}{hA_s}"
            )

        with cols[1]:
            st.markdown("**Theoretical Steady-State Temperature**")

            st.latex(
                r"T_{ss}=T_\infty+\frac{I^2R}{hA_s}"
            )

        cols = st.columns(2)

        with cols[0]:
            st.markdown("**Transient Temperature Response**")

            st.latex(
                r"T(t)=T_\infty+\frac{I^2R}{hA_s}"
                r"\left(1-e^{-t/\tau}\right)"
            )

        with cols[1]:
            st.markdown("**Theoretical Melting Onset Time**")

            st.latex(
                r"t_m=-\tau\ln\left("
                r"1-\frac{hA_s(T_m-T_\infty)}{I^2R}"
                r"\right)"
            )

        st.write(
            "For positive current and convection coefficient, with initial temperature below melting, a finite melting onset time exists only when "
            "the theoretical steady-state temperature "
            "exceeds the melting temperature."
        )

        st.latex(
            r"I^2R>hA_s(T_m-T_\infty)"
        )
        st.subheader("Equation nomenclature")
        st.dataframe(pd.DataFrame([
            ("T, T∞, Tm, Tss", "Element, ambient, melting and steady-state temperatures", "°C"),
            ("t, tm, τ", "Time, melting onset time, thermal time constant", "s"),
            ("I, R", "Applied current; electrical resistance", "A; Ω"),
            ("ρe, ρm", "Electrical resistivity; mass density", "Ω·m; kg/m³"),
            ("L, d", "Element length and diameter", "m"),
            ("Ac, As, V", "Cross-sectional area; lateral area; volume", "m²; m²; m³"),
            ("m, cp, h", "Mass; specific heat; convection coefficient", "kg; J/(kg·K); W/(m²·K)"),
            ("U, Qloss", "Internal energy; cumulative heat loss", "J"),
            ("Ẇelectrical, Q̇loss", "Electrical input power; heat loss rate", "W")
        ], columns=["Symbol", "Meaning", "SI units / temperature scale"]), hide_index=True, width="stretch", height=380)


    with tabs[1]:
        st.subheader("Fuse Element Geometry")

        st.write(
            "The fuse element is represented as a uniform "
            "solid cylinder with adjustable diameter and length."
        )

        st.markdown("**Cylindrical element schematic (not to scale)**")
        import plotly.graph_objects as go
        fig = go.Figure()
        fig.add_shape(type="rect", x0=1, x1=7, y0=1, y1=2, fillcolor="#B87940", line_color="#D6A478")
        for x in (1,7):
            fig.add_shape(type="circle", x0=x-.23, x1=x+.23, y0=1, y1=2, fillcolor="#B87940", line_color="#D6A478")
        fig.add_annotation(x=4,y=.55,text="←──────── Length, L ────────→",showarrow=False,font=dict(size=16))
        fig.add_annotation(x=7.65,y=1.5,text="↕ d",showarrow=False,font=dict(size=16))
        fig.update_layout(height=190, margin=dict(l=10,r=10,t=10,b=10), xaxis=dict(visible=False,range=[0,9],fixedrange=True), yaxis=dict(visible=False,range=[0,3],fixedrange=True), paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Cross-Sectional Area**")

            st.latex(
                r"A_c=\frac{\pi d^2}{4}"
            )

            st.markdown("**Volume**")

            st.latex(
                r"V=A_cL"
            )

        with col2:

            st.markdown("**Lateral Surface Area**")

            st.latex(
                r"A_s=\pi dL"
            )

            st.markdown("**Element Mass**")

            st.latex(
                r"m=\rho_m V"
            )

        st.caption(
            "End-face convection and thermal conduction "
            "through the terminals are neglected."
        )

        st.subheader("Material Properties")

        st.write("Copper is the default material. Six hypothetical pure-metal elements are available. Properties are held constant throughout each simulation.")
        material_data = pd.DataFrame([
            {"Material": name, "Density (kg/m³)": m["density"],
             "Specific heat (J/kg·K)": m["cp"],
             "Resistivity (Ω·m)": f'{m["resistivity"]:.3e}',
             "Melting threshold (°C)": m["melting_temp"]}
            for name, m in MATERIALS.items()
        ])
        st.dataframe(material_data, width="stretch", hide_index=True, height=280)
        st.markdown(f"**Source:** {MATERIAL_SOURCE} [Reference table]({MATERIAL_SOURCE_URL})")
        st.caption("Density and resistivity at 20°C; specific heat at 25°C. These are hypothetical element properties, not manufacturer internal specifications.")

    with tabs[2]:
        st.subheader("Initial and Boundary Conditions")

        st.markdown("""
        - Initial element temperature equals ambient temperature.
        - Applied electrical current remains constant.
        - Ambient temperature remains constant.
        - Heat transfer coefficient remains constant.
        - Electrical heating is uniformly distributed.
        - Convective cooling occurs over the lateral surface.
        """)

        st.latex(
            r"T(0)=T_\infty"
        )

        st.latex(
            r"Q_{\mathrm{loss}}(0)=0,\qquad \dot Q_{\mathrm{loss}}(0)=0"
        )

        st.subheader("Modeling Assumptions")

        assumptions = pd.DataFrame({
            "Assumption": [
                "Lumped thermal system",
                "Constant material properties",
                "Uniform cylindrical geometry",
                "Constant applied current",
                "Constant convection coefficient",
                "Closed thermodynamic system",
                "Fixed ambient temperature",
                "Negligible thermal expansion"
            ],
            "Implication": [
                "Temperature is spatially uniform.",
                "Resistance and heat capacity remain constant.",
                "Cross-sectional area does not vary along the element.",
                "Electrical heating power remains constant.",
                "Cooling conditions do not change with time.",
                "Element mass remains constant before melting.",
                "The surroundings act as a thermal reservoir.",
                "Element dimensions remain unchanged."
            ]
        })

        st.dataframe(
            assumptions,
            width="stretch",
            hide_index=True, height=350
        )

    with tabs[3]:
        st.subheader("Numerical Method")

        st.write(
            "The governing differential equations are solved "
            "using SciPy's solve_ivp function with its default "
            "adaptive Runge-Kutta RK45 integration method."
        )

        numerical_data = pd.DataFrame({
            "Parameter": [
                "Numerical Solver",
                "Integration Method",
                "Relative Tolerance",
                "Absolute Tolerance",
                "Output Samples (resampled)",
                "Termination Condition"
            ],
            "Specification": [
                "scipy.integrate.solve_ivp",
                "Adaptive RK45",
                "1 × 10⁻⁸",
                "1 × 10⁻⁹",
                "601",
                "Melting onset or simulation duration"
            ]
        })

        st.dataframe(
            numerical_data,
            width="stretch",
            hide_index=True, height=280
        )

        st.write(
            "The numerical solution is compared against the "
            "closed-form analytical solution. Energy conservation "
            "is additionally checked using independent trapezoidal "
            "integration of the convective heat transfer rate."
        )

    with tabs[4]:
        st.subheader("Model Limitations")

        limitations = pd.DataFrame({
            "Neglected Phenomenon": [
                "Temperature-dependent resistivity",
                "Temperature-dependent specific heat",
                "Thermal radiation",
                "Terminal heat conduction",
                "Spatial temperature gradients",
                "Latent heat of fusion",
                "Molten metal movement",
                "Electrical arcing",
                "Arc extinguishing mechanisms",
                "Transient fault current waveforms"
            ],
            "Potential Effect": [
                "Electrical heating may increase with temperature.",
                "Thermal energy storage may differ.",
                "Additional heat loss occurs at high temperatures.",
                "Terminals may provide additional cooling.",
                "Localized hot spots may develop.",
                "Complete melting requires additional energy.",
                "Physical separation is not explicitly modeled.",
                "Current may continue after element separation.",
                "Actual interruption time may differ.",
                "Heating may vary with the electrical waveform."
            ]
        })

        st.dataframe(
            limitations,
            width="stretch",
            hide_index=True, height=420
        )

        st.write("The lumped approximation assumes negligible internal temperature gradients; its validity is not established for every geometry or operating condition. Manufacturer virtual pre-arcing data are approximate digitized reference points, not experimental validation of this model.")

        st.warning(
            "Melting onset does not represent total fuse clearing "
            "time. The visible element separation is a symbolic "
            "representation of reaching the melting threshold, "
            "not a prediction of physical rupture or interruption."
        )

        st.subheader("Intended Application")

        st.markdown("""
        FuseLab is designed to demonstrate:

        - The First Law of Thermodynamics.
        - Transient thermal energy storage.
        - Electrical-to-thermal energy conversion.
        - Convective heat transfer.
        - Thermal time constants and equilibrium.
        - The relationship between geometry and thermal response.
        - Engineering design trade-offs and material selection.
        - Numerical model verification.
        """)

        st.info(
            "FuseLab is an educational thermodynamics laboratory, "
            "not a commercial fuse sizing, selection, coordination, "
            "or electrical protection tool."
        )




    st.caption("FuseLab | AME 310 Virtual Thermodynamics Laboratory")
