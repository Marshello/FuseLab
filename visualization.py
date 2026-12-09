
import plotly.graph_objects as go


# ==================================================
# TEMPERATURE-DEPENDENT COLOR
# ==================================================

def temperature_color(temperature, ambient=25, melting_temp=1085):

    ratio = (temperature - ambient) / (melting_temp - ambient)
    ratio = max(0, min(1, ratio))

    red = int(184 + 71 * ratio)
    green = int(115 - 75 * ratio)
    blue = int(51 - 41 * ratio)

    return f"rgb({red},{green},{blue})"


# ==================================================
# FUSE VISUALIZATION
# ==================================================

def draw_fuse(
    temperature=25,
    ambient=25,
    melting_temp=1085,
    current=0,
    elapsed_time=0
):

    color = temperature_color(
        temperature, ambient, melting_temp
    )

    fig = go.Figure()

    # Fuse housing
    fig.add_shape(
        type="rect",
        x0=1, x1=9,
        y0=1, y1=3,
        line=dict(color="gray", width=2),
        fillcolor="rgba(150,180,200,0.08)"
    )

    # Left terminal
    fig.add_shape(
        type="rect",
        x0=0.5, x1=1.5,
        y0=0.8, y1=3.2,
        line=dict(color="gray"),
        fillcolor="silver"
    )

    # Right terminal
    fig.add_shape(
        type="rect",
        x0=8.5, x1=9.5,
        y0=0.8, y1=3.2,
        line=dict(color="gray"),
        fillcolor="silver"
    )

    # Copper fuse element
    if temperature >= melting_temp - 0.001:

        # Left melted segment
        fig.add_shape(
            type="path",
            path=(
                "M 1.5,1.85 "
                "L 4.75,1.85 "
                "L 4.65,1.95 "
                "L 4.80,2.05 "
                "L 4.70,2.15 "
                "L 1.5,2.15 Z"
            ),
            line=dict(color=color),
            fillcolor=color
        )

        # Right melted segment
        fig.add_shape(
            type="path",
            path=(
                "M 8.5,1.85 "
                "L 5.30,1.85 "
                "L 5.40,1.95 "
                "L 5.25,2.05 "
                "L 5.35,2.15 "
                "L 8.5,2.15 Z"
            ),
            line=dict(color=color),
            fillcolor=color
        )

    else:

        # Intact copper element
        fig.add_shape(
            type="rect",
            x0=1.5, x1=8.5,
            y0=1.85, y1=2.15,
            line=dict(color=color),
            fillcolor=color
        )

    # Temperature label
    fig.add_annotation(
        x=5, y=3.7,
        text=f"Element Temperature: {temperature:.1f} °C",
        showarrow=False,
        font=dict(size=20, color=color)
    )

    # Current and time labels
    fig.add_annotation(
        x=5, y=0.2,
        text=(
            f"Current: {current:.1f} A"
            f" | Time: {elapsed_time:.2f} s"
        ),
        showarrow=False,
        font=dict(size=14)
    )

    # Melting onset indicator
    if temperature >= melting_temp - 0.001:

        fig.add_annotation(
            x=5, y=4.4,
            text="MELTING ONSET",
            showarrow=False,
            font=dict(size=18, color="red")
        )

    fig.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            range=[0, 10],
            visible=False,
            fixedrange=True
        ),
        yaxis=dict(
            range=[-0.5, 5],
            visible=False,
            fixedrange=True
        ),
        showlegend=False
    )

    return fig


# ==================================================
# INITIAL VISUALIZATION TEST
# ==================================================

if __name__ == "__main__":

    fig = draw_fuse(
        temperature=800,
        current=150,
        elapsed_time=5
    )

    fig.show()
