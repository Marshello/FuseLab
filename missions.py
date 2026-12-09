"""FuseLab educational engineering missions."""
import numpy as np
import pandas as pd
import streamlit as st
from controls import persistent_widget
import streamlit.components.v1 as components
import plotly.graph_objects as go
from visual_style import style_2d_chart
from physics import simulate_fuse, time_to_melt, fuse_properties
from controls import precise_slider
from live_renderer import build_live_html
from cad_visualization import create_cad_figure
from siba_catalog import ROWS
from tcc import DATA
from materials import MATERIALS, MATERIAL_SOURCE_URL

NAMES = ['Thermal Management', 'Controlled Melting', 'Thermal Design Challenge',
         'Manufacturer Data Investigation', 'Theory vs. Reality', 'Material Selection Challenge']


def feedback(checks):
    for passed, message in checks:
        (st.success if passed else st.error)(message)
    return all(passed for passed, _ in checks)


def thermal_feedback(checks):
    passed = all(ok for ok, _ in checks)
    text = "\n\n".join(("✓ " if ok else "✗ ") + message for ok, message in checks)
    (st.success if passed else st.error)(text)
    return passed


def thermal_mission(n):
    current, ambient, duration, diameter, length, h = 100, 25, 60, 1., 50., 50
    left, right = st.columns([1, 3], gap="medium")
    with left:
        st.markdown("**Mission objective and controls**")
        if n == 0:
            st.info('Keep a copper element below melting onset at 100 A for 60 s by adjusting cooling.')
            h = precise_slider('Cooling coefficient (W/m²K)', 10, 200, 50, key='m1_h')
            st.caption('Hint: convection removes heat at a rate proportional to temperature difference.')
        elif n == 1:
            st.info('Find a current that produces melting onset between 5 and 10 s.')
            current = precise_slider('Applied current (A)', 0, 200, 60, key='m2_i')
            st.caption('Hint: Joule heating scales with current squared.')
        elif n == 5:
            current = 60
            st.info("Choose a material that survives 60 A for 60 s, stays below 550°C and has a mass below 0.40 g. Geometry and cooling are fixed.")
            st.markdown(f"[Material reference]({MATERIAL_SOURCE_URL})")
            st.caption("Hint: consider resistivity, heat capacity, density and melting threshold together.")
        else:
            st.info('At 100 A for 60 s, keep temperature below 500°C and element mass below 0.5 g.')
            diameter = precise_slider('Element diameter (mm)', .5, 2., 1., step=.05, key='m3_d')
            h = precise_slider('Cooling coefficient (W/m²K)', 10, 200, 50, key='m3_h')
            st.caption('Hint: diameter affects resistance, mass and cooling area.')
        material = "Copper"
        if n == 5:
            material = persistent_widget(st.selectbox, "Element material", list(MATERIALS), key="m6_material")
        signature = (n, current, ambient, duration, diameter, length, h, material)
        st.markdown("**Operating conditions**")
        st.caption(f'{material} | {current:g} A | {ambient} °C | {duration} s  \nDiameter: {diameter:g} mm | Length: {length:g} mm | h: {h:g} W/m²K')
        with st.expander("Success criteria", expanded=False):
            criteria = {
                0: ["Complete 60 s without melting", "Peak temperature below 1084.9 °C"],
                1: ["Melting onset between 5 and 10 s"],
                2: ["Complete 60 s without melting", "Peak temperature below 500 °C", "Mass below 0.5 g"],
                5: ["Complete 60 s without melting", "Peak temperature below 550 °C", "Mass below 0.40 g"],
            }
            for criterion in criteria[n]:
                st.markdown(f"- {criterion}")
        prepare_col, evaluate_col = st.columns(2, gap="small")
        if prepare_col.button('Prepare simulation', key=f'prepare_{n}', type='primary', use_container_width=True):
            r = simulate_fuse(current=current, ambient=ambient, duration=duration,
                              diameter=diameter/1000, length=length/1000, h=h, material=material)
            st.session_state['mission_run'] = (signature, r, build_live_html(r['time'], r['temperature'], melted=r['melted'], result=r, diameter_mm=diameter, length_mm=length))
            st.session_state.pop('mission_evaluated', None)
        run = st.session_state.get('mission_run')
        ready = run is not None and run[0] == signature
        if evaluate_col.button('Evaluate mission', key=f'eval_{n}', disabled=not ready, use_container_width=True):
            st.session_state['mission_evaluated'] = signature
        st.caption('Evaluation uses the full computed trajectory.' if ready else 'Prepare the simulation to begin playback.')
        result_slot = st.container()
    with right:
        st.markdown("**Live thermal visualization**")
        if not ready:
            measurements, cad = st.columns([1, 1], gap="small")
            with cad:
                fig = create_cad_figure(temperature=ambient, diameter_mm=diameter, length_mm=length, material=material, ambient=ambient, melting_temp=MATERIALS[material]["melting_temp"])
                st.plotly_chart(fig, width='stretch', key=f'm_preview_{n}', config={'displayModeBar': False})
            with measurements:
                st.markdown("**Live measurements**")
                labels = ['Element temperature', 'Elapsed time', 'Pre-melt heating power', 'Electrical resistance', 'Thermal time constant', 'Stored thermal energy', 'Convective heat loss', 'Melting threshold']
                props = fuse_properties(diameter=diameter/1000, length=length/1000, h=h, material=material)
                values = [f'{ambient:.1f} °C', '0 s', f'{current**2*props["resistance"]:.2f} W', f'{props["resistance"]*1000:.3f} mΩ', f'{props["tau"]:.2f} s', '0 J', '0 J', f'{props["melting_temp"]:.2f} °C']
                for i in range(0, len(labels), 2):
                    a, b = st.columns(2)
                    a.metric(labels[i], values[i])
                    b.metric(labels[i+1], values[i+1])
        else:
            _, r, html = run
            components.html(html, height=1550, scrolling=False)
    if not ready or st.session_state.get('mission_evaluated') != signature:
        return False
    temp, elapsed, mass = float(max(r['temperature'])), float(r['time'][-1]), r['properties']['mass']*1000
    with result_slot:
        st.markdown("**Mission results**")
        with st.container(key="mission_result_metrics"):
            st.markdown("""
                <style>
                .st-key-mission_result_metrics [data-testid="stMetricValue"] {
                    font-size: 1rem !important;
                    white-space: normal !important;
                    overflow-wrap: anywhere;
                }
                .st-key-mission_result_metrics [data-testid="stMetricValue"] > div {
                    font-size: inherit !important;
                    white-space: normal !important;
                    overflow: visible !important;
                    text-overflow: clip !important;
                    overflow-wrap: anywhere;
                }
                </style>
                """, unsafe_allow_html=True)
            a, b, c = st.columns(3, gap='small')
            a.metric('Peak temp.', f'{temp:.1f} °C')
            b.metric('Elapsed', f'{elapsed:.3f} s')
            c.metric('Mass', f'{mass:.4f} g')
    with result_slot:
        if n == 5:
            return thermal_feedback([(not r["melted"] and elapsed >= duration-1e-8, "Complete 60 s without melting."), (temp < 550, "Peak temperature below 550°C."), (mass < .40, "Element mass below 0.40 g.")])
        if n == 1:
            return thermal_feedback([(r['melted'] and 5 <= elapsed <= 10, 'Melting onset must occur between 5 and 10 s.')])
        checks = [(not r['melted'] and elapsed >= duration-1e-8, 'Complete 60 s without melting.'), (temp < (500 if n==2 else 1084.9), f'Peak temperature below {500 if n==2 else 1084.9} °C.')]
        if n == 2:
            checks.append((mass < .5, 'Element mass below 0.5 g.'))
        return thermal_feedback(checks)


def catalog_mission():
    st.info('Calculate cold-resistance heating and effective operating resistance using the SIBA catalog.')
    left, right = st.columns([1, 1.4], gap="medium")
    with left:
        rating = persistent_widget(st.selectbox, 'Reference rating (A)', [r[0] for r in ROWS], key='m4_rating')
        _, milliohms, power, *_ = next(r for r in ROWS if r[0]==rating)
        resistance = milliohms/1000
        a,b = st.columns(2)
        a.metric('Cold resistance', f'{resistance:g} Ω'); b.metric('Rated power loss', f'{power:g} W')
        st.latex(r'P_{cold}=I_n^2R_{cold},\qquad R_{eff}=P_{rated}/I_n^2')
    with right:
        p = persistent_widget(st.number_input, 'Your calculated cold heating (W)', min_value=0., format='%.4f', key='m4_p')
        r = persistent_widget(st.number_input, 'Your calculated effective resistance (Ω)', min_value=0., format='%.4f', key='m4_r')
        q = persistent_widget(st.radio, 'What does effective resistance represent?', ['Select an answer', 'Measured internal element temperature', 'Assembly-level equivalent inferred from rated power loss', 'Cold resistance measured directly'], key='m4_q')
    st.caption('Source: SIBA HHD-BVT, printed p. 156, without striker. Answers accepted within 2%.')
    if st.button('Evaluate mission', key='m4_eval'):
        return feedback([(np.isclose(p,rating**2*resistance,rtol=.02), 'Cold heating calculation (I²R).'), (np.isclose(r,power/rating**2,rtol=.02), 'Effective resistance calculation (P/I²).'), (q.startswith('Assembly-level'), 'Interpretation of effective resistance.')])
    return False


def comparison_mission():
    st.info('Compare a hypothetical copper element with digitized SIBA virtual pre-arcing data. Explain why the curves differ.')
    if not DATA.exists():
        st.error('Missing siba_tcc_data.csv in the project folder.'); return False
    data = pd.read_csv(DATA)
    left, right = st.columns([1, 2], gap="medium")
    with left:
        rating = persistent_widget(st.selectbox, 'Reference rating (A)', sorted(data.rated_current_A.unique()), key='m5_rating')
        d = data[data.rated_current_A==rating].sort_values('prospective_current_A')
        x,y = d.prospective_current_A.to_numpy(), d.virtual_pre_arcing_time_s.to_numpy()
        current = persistent_widget(st.slider, 'Comparison current (A)', float(x[0]), float(x[-1]), float(np.sqrt(x[0]*x[-1])), key=f'm5_i_{rating}')
        diameter = persistent_widget(st.number_input, 'Hypothetical diameter (mm)', .01, 5., .10, .01, key='m5_d')
    with right:
        currents = np.geomspace(x[0],x[-1],400)
        times = np.array([time_to_melt(i,diameter=diameter/1000) for i in currents]); valid=np.isfinite(times)&(times>0)
        fig=go.Figure(); fig.add_scatter(x=x,y=y,mode='lines+markers',line=dict(color='#38BDF8',width=2.5),name='SIBA digitized virtual pre-arcing'); fig.add_scatter(x=currents[valid],y=times[valid],mode='lines',line=dict(color='#FBBF24',dash='dash',width=2.5),name='Hypothetical melting onset'); fig.add_vline(x=current, line_dash='dot', line_color='#CBD5E1', line_width=2, showlegend=True, name=f'Comparison current ({current:.2f} A)')
        fig.update_layout(xaxis_type='log',yaxis_type='log',xaxis_title='Current magnitude (A)',yaxis_title='Time (s)',height=390, paper_bgcolor='#142031', plot_bgcolor='#142031', font=dict(size=14), legend=dict(orientation='h',x=.5,xanchor='center',y=-.22), margin=dict(l=65,r=20,t=25,b=85))
        st.plotly_chart(style_2d_chart(fig, height=420), width='stretch', theme=None)
        ref=10**np.interp(np.log10(current),np.log10(x),np.log10(y)); model=time_to_melt(current,diameter=diameter/1000)
        a,b=st.columns(2); a.metric('Model melting onset',f'{model:.4g} s' if np.isfinite(model) else 'No melting predicted'); b.metric('Published estimate',f'{ref:.4g} s')
    with left:
        expected='No melting predicted' if not np.isfinite(model) else 'Model is slower' if model>ref else 'Model is faster' if model<ref else 'Equal times'
        q=persistent_widget(st.radio, 'Which describes this comparison?', ['Select an answer','No melting predicted','Model is slower','Model is faster','Equal times'],key='m5_q')
        reason=persistent_widget(st.radio, 'Does matching a curve establish a validated commercial fuse model?', ['Select an answer','Yes','No — internal geometry, materials, cooling and current waveforms are not established'],key='m5_reason')
    st.caption('SIBA printed p. 158, graph H00213-33_0. Approximate log-log interpolation; no extrapolation. Constant applied current is not equivalent to prospective RMS current. Theoretical model uses 25°C, h = 50 W/m²K and 50 mm length.')
    if st.button('Evaluate mission',key='m5_eval'):
        return feedback([(q==expected,'Correct interpretation of the selected comparison.'),(reason.startswith('No —'),'Correct interpretation of model limitations.')])
    return False


def mission_mode():
    st.header('Engineering Mission Mode')
    st.write('Apply thermodynamics, CAD visualization and manufacturer data to six educational challenges.')
    completed=st.session_state.setdefault('missions_completed',set())
    progress = st.empty()
    progress.progress(len(completed)/len(NAMES),text=f'{len(completed)} of {len(NAMES)} missions completed')
    n=persistent_widget(st.selectbox, 'Select a mission',range(len(NAMES)),format_func=lambda i:f'{"✓ " if i in completed else ""}Mission {i+1} — {NAMES[i]}', key="missions_117")
    st.subheader(NAMES[n])
    passed=thermal_mission(n) if n<3 or n==5 else catalog_mission() if n==3 else comparison_mission()
    if passed:
        completed.add(n)
        progress.progress(len(completed)/len(NAMES),text=f'{len(completed)} of {len(NAMES)} missions completed')
        st.success('MISSION COMPLETE — All requirements satisfied.')
    st.caption('Educational model only. Symbolic separation is not total clearing. Not for protection coordination or field selection.')
