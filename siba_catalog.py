"""Educational manufacturer reference; SIBA HHPT, printed page 156."""
import streamlit as st
from html import escape
from controls import persistent_widget
import pandas as pd
from materials import get_material_names, get_material, MATERIAL_SOURCE, MATERIAL_SOURCE_URL
from physics import fuse_properties
import plotly.graph_objects as go
from visual_style import style_2d_chart

# Rated current, cold resistance (mOhm), rated power loss (W),
# minimum breaking current (A), pre-arcing I²t, total I²t min/max.
ROWS = [
    (0.5, 64800, 23, 5, 1.6, 3.2, 5.9),
    (1, 10200, 14, 8, 0.63, 1.2, 1.8),
    (2, 4500, 25, 16, 3.2, 6.5, 9.8),
    (2.5, 3050, 27, 20, 7.2, 21, 35),
    (3.15, 2150, 30, 24, 17, 32, 48),
    (4, 1550, 35, 32, 31, 62, 90),
    (5, 1250, 44, 40, 40, 80, 125),
]
COLS = ['Rated current (A)', 'Cold resistance (mΩ)', 'Rated power loss (W)', 'Minimum breaking current (A)', 'Pre-arcing I²t (A²s)', 'Total I²t min (A²s)', 'Total I²t max (A²s)']

def siba_catalog_page():
    st.header('Fuse Characteristics')
    st.caption('Explore theoretical element properties and published commercial fuse data separately.')
    theoretical, manufacturer = st.tabs(["Theoretical material properties", "SIBA catalog"])
    with theoretical:
        material_characteristics()
    with manufacturer:
        manufacturer_characteristics()


def compact_cards(items, columns=2):
    cards = ''.join(
        f'<div style="background:#1E293B;border:1px solid #334155;border-radius:8px;padding:9px 12px;min-width:0">'
        f'<div style="font-size:14px;color:#CBD5E1;line-height:1.3">{escape(label)}</div>'
        f'<div style="font-size:22px;font-weight:700;color:#F1F5F9;line-height:1.3">{escape(value)}</div></div>'
        for label, value in items
    )
    st.markdown(f'<div style="display:grid;grid-template-columns:repeat({columns},minmax(0,1fr));gap:8px">{cards}</div>', unsafe_allow_html=True)


def style_chart(fig, height=350):
    return style_2d_chart(fig, height=max(height, 370), legend=len(fig.data)>1)


def manufacturer_characteristics():
    df = pd.DataFrame(ROWS, columns=COLS)
    df.insert(0, 'Article number', [f'3033711.{r[0]:g}' for r in ROWS])
    df['Cold resistance (Ω)'] = df[COLS[1]] / 1000
    df['Cold heating at rated current (W)'] = df[COLS[0]]**2 * df['Cold resistance (Ω)']
    st.caption('Potential transformer (PT) | 38.5 kV | Current-limiting, back-up | Without striker')
    left, right = st.columns([1, 1.55])
    with left:
        st.subheader('Fuse selection')
        rated = persistent_widget(st.selectbox, 'Rated current (A)', df[COLS[0]].tolist(), format_func=lambda x: f'{x:g} A', key="siba_catalog_32")
        row = df.loc[df[COLS[0]] == rated].iloc[0]
        resistance = float(row['Cold resistance (Ω)'])
        st.caption(f"Selected article: {row['Article number']} | Reference dataset only")
        st.subheader('Electrical characteristics')
        compact_cards([('Rated voltage','38.5 kV'), ('Cold resistance',f'{resistance:g} Ω'),
                       ('Rated power loss',f'{row[COLS[2]]:g} W'), ('Minimum breaking current',f'{row[COLS[3]]:g} A'),
                       ('Rated breaking current','40 kA'), ('Pre-arcing I²t',f'{row[COLS[4]]:g} A²s'),
                       ('Total I²t — min',f'{row[COLS[5]]:g} A²s'), ('Total I²t — max',f'{row[COLS[6]]:g} A²s')])
        st.caption('Total I²t values at 0.87 times rated voltage, as tabulated.')
        st.subheader('Physical characteristics')
        compact_cards([('Dimension E','537 mm'),('Outer diameter','53 mm'),('Assembly mass','2.7 kg')],3)
        st.caption('Assembly dimensions and mass are not internal fusible-element properties.')
    with right:
        st.subheader('Electrical heating investigation')
        st.latex(r'P_{cold}=I^2R_{cold}')
        a,b = st.columns(2)
        current = persistent_widget(a.number_input, 'Applied current (A)', min_value=0.0, max_value=float(rated), value=float(rated), step=0.01, key=f'characteristics_current_{rated:g}')
        with b:
            compact_cards([('Estimated cold-resistance heating',f'{current**2*resistance:.3f} W')],1)
        st.caption('Constant cold-resistance estimate only; not a prediction of operating temperature or clearing time.')
        st.subheader('Rated-current power comparison')
        labels = [f'{x:g}' for x in df[COLS[0]]]
        fig = go.Figure()
        fig.add_bar(x=labels, y=df['Cold heating at rated current (W)'], name='Calculated cold I²R', marker_color='#38BDF8')
        fig.add_bar(x=labels, y=df[COLS[2]], name='Catalog rated power loss', marker_color='#FBBF24')
        fig.update_layout(barmode='group', xaxis_title='Rated current (A)', yaxis_title='Power (W)')
        fig.update_xaxes(type='category', categoryorder='array', categoryarray=labels)
        st.plotly_chart(style_chart(fig, 350), width='stretch', theme=None)
        st.caption('Cold resistance and rated-current power loss describe different thermal conditions. Their difference is not a numerical solver error.')
    with st.expander('Reference data and source documentation'):
        st.write('**Source:** SIBA HHD-BVT, 2022 catalog, printed p. 156 (PDF p. 157); HHPT excerpt, PDF p. 24. Without striker.')
        st.write(f"**Selected article number:** {row['Article number']}")
        st.dataframe(df, hide_index=True, width='stretch')
        st.download_button('Download reference data (CSV)', df.to_csv(index=False), 'siba_hhd_bvt.csv', 'text/csv')
    st.warning('Educational reference only. Internal geometry, thermal properties and cooling are not established by this dataset. Do not use this page for protection coordination or field selection.')


def material_characteristics():
    st.subheader("Hypothetical cylindrical element")
    st.caption("These are generic pure-metal properties, not SIBA internal element specifications.")
    a, b, c = st.columns(3)
    diameter = persistent_widget(a.number_input, "Diameter (mm)", min_value=0.1, max_value=2.0, value=1.0, step=0.1, key="mat_char_d")
    length = persistent_widget(b.number_input, "Length (mm)", min_value=10.0, max_value=100.0, value=50.0, step=1.0, key="mat_char_l")
    h = persistent_widget(c.number_input, "Cooling coefficient (W/m²K)", min_value=10.0, max_value=200.0, value=50.0, step=5.0, key="mat_char_h")
    rows = []
    for name in get_material_names():
        m = get_material(name)
        p = fuse_properties(material=name, diameter=diameter/1000, length=length/1000, h=h)
        rows.append({"Material": name, "Density (kg/m³)": m["density"], "Specific heat (J/kg·K)": m["cp"], "Resistivity (Ω·m)": m["resistivity"], "Melting point (°C)": m["melting_temp"], "Mass (g)": p["mass"]*1000, "Resistance (mΩ)": p["resistance"]*1000, "Heat capacity (J/K)": p["thermal_capacity"], "Time constant (s)": p["tau"]})
    df = pd.DataFrame(rows)
    st.latex(r"R=\rho_e L/A_c,\quad C=mc_p,\quad \tau=C/(hA_s)")
    st.dataframe(df, hide_index=True, width="stretch", height=250,
                 column_config={"Resistivity (Ω·m)": st.column_config.NumberColumn(format="%.3e")})
    left, right = st.columns([1, 2.7])
    with left:
        metric = persistent_widget(st.selectbox, "Compare property", list(df.columns[1:]), index=6, key="mat_char_metric")
        st.download_button("Download theoretical properties (CSV)", df.to_csv(index=False), "fuselab_material_properties.csv", "text/csv")
        st.markdown(f"**Source:** {MATERIAL_SOURCE} [Reference table]({MATERIAL_SOURCE_URL})")
        st.caption("Density and resistivity at 20°C; specific heat at 25°C. Properties are held constant in the model. Derived quantities use the selected hypothetical geometry and lateral convection only.")
    with right:
        colors = [get_material(name)["color"] for name in df["Material"]]
        fig = go.Figure(go.Bar(x=df["Material"], y=df[metric], marker_color=colors))
        fig.update_layout(xaxis_title="Material", yaxis_title=metric)
        st.plotly_chart(style_chart(fig, 300), width="stretch", theme=None)
