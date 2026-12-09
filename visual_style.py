"""Presentation-only styling for FuseLab."""
import streamlit as st


def apply_visual_style():
    st.markdown('''<style>
    .stApp { background: #0F172A; color: #F1F5F9; }
    [data-testid="stSidebar"] { background: #1E293B; border-right: 1px solid #334155; }
    .block-container { padding-top: 2.5rem; padding-bottom: 3rem; max-width: none !important; width: 100%; padding-left: 2rem; padding-right: 2rem; }
    h1 { font-size: 3rem !important; color: #38BDF8 !important; }
    h2 { font-size: 2rem !important; }
    h3 { font-size: 1.5rem !important; }
    [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { font-size: 1.15rem; line-height: 1.6; }
    [data-testid="stWidgetLabel"] p { font-size: 1.1rem; font-weight: 600; }
    [data-testid="stCaptionContainer"] p { font-size: 1rem; color: #CBD5E1; }
    [data-testid="stMetric"] { background: #1E293B; border: 1px solid #334155; border-radius: 10px; padding: 16px; }
    [data-testid="stMetricValue"] { font-size: 2rem; }
    [data-testid="stMetricLabel"] p { font-size: 1.05rem; }
    [data-testid="stSidebar"] label p { font-size: 1.15rem; }
    [data-testid="stTabs"] button p { font-size: 1.15rem; font-weight: 600; }
    .stButton button, .stDownloadButton button { border-radius: 8px; font-weight: 600; }
    .katex-display { font-size: 1.25em; }
    hr { border-color: #334155 !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label { padding: 4px 0; }
    [data-testid="stSidebar"] [role="radiogroup"] label p { font-size: 1.15rem; }
    [data-testid="stMarkdownContainer"] a, [data-testid="stCaptionContainer"] a { color: #7DD3FC !important; opacity: 1 !important; text-decoration: underline; }
    [data-testid="stPlotlyChart"]:has(.gl-container) { border: 1px solid #475569; border-radius: 10px; overflow: hidden; }
    [data-testid="stMetricValue"] > div { font-size: clamp(1.25rem, 1.8vw, 2rem) !important; font-weight: 650; }
    [data-testid="stMetricLabel"] p { white-space: normal; }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: #263B50; border-radius: 8px; }
    [data-testid="stSidebar"] [role="radiogroup"] label { padding: 6px 8px; }
    [data-testid="stTabs"] button { padding: .65rem .45rem; }
    .stButton button, .stDownloadButton button { min-height: 2.75rem; }
    .stButton button p, .stDownloadButton button p { font-size: 1.05rem; }
    [data-testid="stNumberInput"] input, [data-testid="stTextInput"] input, [data-testid="stSelectbox"] [role="combobox"] { font-size: 1.05rem; }
    [data-testid="stAlert"] p { font-size: 1.05rem; }
    /* Explicitly override nested Streamlit Markdown typography. */
    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] div,
    [data-testid="stMetricValue"] p,
    [data-testid="stMetricValue"] span {
        font-size: clamp(1.25rem, 1.65vw, 1.85rem) !important;
        font-weight: 700 !important;
        line-height: 1.25 !important;
    }
    [data-testid="stMetricLabel"] p { font-size: 1rem !important; }
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stCaptionContainer"] span {
        color: #CBD5E1 !important;
        opacity: 1 !important;
    }
    @media (max-width: 800px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        h1 { font-size: 2.35rem !important; }
        h2 { font-size: 1.65rem !important; }
    }
    </style>''', unsafe_allow_html=True)


# Shared 2D chart styling. CAD figures deliberately use their own layout.
CHART_COLORS = ["#38BDF8", "#FBBF24", "#34D399", "#A78BFA", "#FB7185", "#60A5FA", "#F97316"]
CHART_STYLE = {
    "paper_bgcolor": "#0F172A", "plot_bgcolor": "#0F172A",
    "font": {"size": 15, "color": "#F1F5F9"},
    "colorway": CHART_COLORS,
    "legend": {"orientation": "h", "x": .5, "xanchor": "center", "y": -.24, "yanchor": "top", "font": {"size": 14}},
    "margin": {"l": 70, "r": 20, "t": 45, "b": 105},
}
CHART_AXIS = {"title": {"font": {"size": 17}, "standoff": 10}, "tickfont": {"size": 15}, "automargin": True, "gridcolor": "#334155", "zerolinecolor": "#475569"}


def style_2d_chart(fig, height=400, title=None, legend=True, legend_rows=2):
    """Apply presentation settings without changing data or axis scales."""
    fig.update_layout(**CHART_STYLE, height=height, showlegend=legend)
    fig.update_layout(margin=dict(t=55 if title else 20, b=65 + 20*legend_rows if legend else 60))
    if title:
        fig.update_layout(title=dict(text=title, x=.5, font=dict(size=20)))
    fig.update_xaxes(**CHART_AXIS)
    fig.update_yaxes(**CHART_AXIS)
    for trace in fig.data:
        if trace.type == "scatter" and (trace.mode is None or "lines" in trace.mode):
            trace.line.width = 2 if trace.line.dash == "dot" else 3
    return fig
