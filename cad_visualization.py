
from pathlib import Path
from functools import lru_cache

import numpy as np
import plotly.graph_objects as go
from stl import mesh
from materials import get_material


# ==================================================
# CAD ASSET DIRECTORY
# ==================================================

ASSET_DIR = Path(__file__).resolve().parent / "assets"


# ==================================================
# LOAD STL GEOMETRY
# ==================================================

@lru_cache(maxsize=8)
def load_stl(filename):

    model = mesh.Mesh.from_file(
        str(ASSET_DIR / filename)
    )

    vertices = model.vectors.reshape(-1, 3)

    vertices, indices = np.unique(
        vertices,
        axis=0,
        return_inverse=True
    )

    faces = indices.reshape(-1, 3)

    return vertices, faces


# Reference STL dimensions in mm. Never modify cached vertices in place.
def scaled_geometry(filename, diameter_mm=1.0, length_mm=50.0):
    if not np.isfinite([diameter_mm, length_mm]).all() or min(diameter_mm, length_mm) <= 0:
        raise ValueError("Geometry dimensions must be positive and finite.")
    vertices, faces = load_stl(filename)
    vertices = vertices.astype(float, copy=True)
    if filename == "terminal_2.stl":
        vertices[:, 2] += length_mm - 50.0
    elif filename in ("ceramic_housing.stl", "copper_element.stl"):
        vertices[:, 2] = 5.0 + (vertices[:, 2] - 5.0) * length_mm / 50.0
        if filename == "copper_element.stl":
            vertices[:, :2] *= diameter_mm / 1.0
    return vertices, faces


# ==================================================
# TEMPERATURE-DEPENDENT COLOR
# ==================================================

def thermal_palette(material="Copper"):
    base = get_material(material)["color"].lstrip("#")
    return [[int(base[i:i+2], 16) for i in (0, 2, 4)],
            [165, 42, 42], [255, 49, 0], [255, 153, 0], [255, 242, 176]]


def temperature_color(temperature, melting_temp=1085, material="Copper", ambient=25):
    ratio = np.clip((temperature - ambient) / max(melting_temp - ambient, 1e-9), 0, 1)
    colors = np.asarray(thermal_palette(material))
    rgb = [round(np.interp(ratio, np.linspace(0, 1, 5), colors[:, i])) for i in range(3)]
    return f"rgb({rgb[0]},{rgb[1]},{rgb[2]})"


# ==================================================
# CREATE INDIVIDUAL CAD PART
# ==================================================

def create_part(filename, name, color, opacity=1.0,
                diameter_mm=1.0, length_mm=50.0):

    vertices, faces = scaled_geometry(filename, diameter_mm, length_mm)

    return go.Mesh3d(
        x=vertices[:, 0],
        y=vertices[:, 1],
        z=vertices[:, 2],

        i=faces[:, 0],
        j=faces[:, 1],
        k=faces[:, 2],

        name=name,
        color=color,
        opacity=opacity,

        flatshading=False,
        showlegend=True,
        hoverinfo="name",

        lighting=dict(
            ambient=0.55,
            diffuse=0.8,
            specular=0.5,
            roughness=0.4,
            fresnel=0.1
        ),

        lightposition=dict(
            x=100,
            y=100,
            z=200
        )
    )


# ==================================================
# THERMAL GLOW
# ==================================================

def add_thermal_glow(fig, temperature, melting_temp=1085,
                     diameter_mm=1.0, length_mm=50.0, material="Copper", ambient=25):

    intensity = np.clip(
        ((temperature - ambient) / max(melting_temp - ambient, 1e-9) - 0.35) / 0.65,
        0,
        1
    )


    color = temperature_color(
        temperature,
        melting_temp, material, ambient
    )

    # Obtain copper element coordinates from STL
    vertices, _ = scaled_geometry("copper_element.stl", diameter_mm, length_mm)

    x_center = (
        vertices[:, 0].min() +
        vertices[:, 0].max()
    ) / 2

    y_center = (
        vertices[:, 1].min() +
        vertices[:, 1].max()
    ) / 2

    z = np.linspace(
        vertices[:, 2].min(),
        vertices[:, 2].max(),
        100
    )

    x = np.full_like(z, x_center)
    y = np.full_like(z, y_center)

    # Multiple translucent layers approximate glow
    for width, opacity in [
        (24, 0.08),
        (16, 0.15),
        (9, 0.35)
    ]:

        fig.add_trace(
            go.Scatter3d(
                x=x,
                y=y,
                z=z,

                mode="lines",

                line=dict(
                    color=color,
                    width=width
                ),

                opacity=float(opacity * intensity),

                showlegend=False,
                hoverinfo="skip"
            )
        )

    return fig


# ==================================================
# TEMPERATURE COLOR SCALE
# ==================================================

def add_temperature_scale(fig, melting_temp=1085, material="Copper", ambient=25):
    colorscale = [[i/4, "rgb(" + ",".join(map(str, rgb)) + ")"]
                  for i, rgb in enumerate(thermal_palette(material))]

    fig.add_trace(
        go.Scatter3d(
            x=[None, None],
            y=[None, None],
            z=[None, None],

            mode="markers",

            marker=dict(
                size=0.1,

                color=[ambient, melting_temp],

                cmin=ambient,
                cmax=melting_temp,

                colorscale=colorscale,
                showscale=True,

                colorbar=dict(
                    title=dict(
                        text="Temperature (°C)",
                        side="right"
                    ),

                    thickness=18,
                    len=0.78,
                    x=0.90,

                    tickvals=np.linspace(
                        ambient,
                        melting_temp,
                        5
                    ),

                    tickformat=".0f"
                )
            ),

            showlegend=False,
            hoverinfo="skip"
        )
    )

    return fig


# ==================================================
# CREATE COMPLETE FUSE MODEL
# ==================================================

# ==================================================
# SYMBOLIC MELTING SEPARATION
# ==================================================

def create_melted_element(
    temperature,
    melting_temp=1085,
    gap=6,
    diameter_mm=1.0, length_mm=50.0, material="Copper", ambient=25
):

    vertices, _ = scaled_geometry("copper_element.stl", diameter_mm, length_mm)

    z_min = vertices[:, 2].min()
    z_max = vertices[:, 2].max()

    gap = min(gap, 0.4 * (z_max - z_min))
    z_mid = (z_min + z_max) / 2

    x_center = (
        vertices[:, 0].min()
        + vertices[:, 0].max()
    ) / 2

    y_center = (
        vertices[:, 1].min()
        + vertices[:, 1].max()
    ) / 2

    radius = (
        vertices[:, 0].max()
        - vertices[:, 0].min()
    ) / 2

    theta = np.linspace(0, 2 * np.pi, 40)

    color = temperature_color(
        temperature,
        melting_temp, material, ambient
    )

    parts = []

    segments = [
        (z_min, z_mid - gap / 2),
        (z_mid + gap / 2, z_max)
    ]

    for index, (start, end) in enumerate(segments):

        z = np.linspace(start, end, 30)

        theta_grid, z_grid = np.meshgrid(
            theta,
            z
        )

        x_grid = (
            x_center
            + radius * np.cos(theta_grid)
        )

        y_grid = (
            y_center
            + radius * np.sin(theta_grid)
        )

        parts.append(
            go.Surface(
                x=x_grid,
                y=y_grid,
                z=z_grid,

                surfacecolor=np.zeros_like(z_grid),

                colorscale=[
                    [0, color],
                    [1, color]
                ],

                cmin=0,
                cmax=1,

                showscale=False,
                showlegend=(index == 0),

                name="Separated Fusible Element",

                hoverinfo="skip",

                lighting=dict(
                    ambient=0.9,
                    diffuse=0.5,
                    specular=0.3
                )
            )
        )

    return parts

def create_cad_figure(temperature=25, melting_temp=1085,
                      separated=None, spark_progress=None,
                      diameter_mm=1.0, length_mm=50.0, material="Copper", ambient=25):

    if separated is None:
        separated = temperature >= melting_temp

    fig = go.Figure()

    # Terminal 1
    fig.add_trace(
        create_part(
            "terminal_1.stl",
            "Terminals",
            "#B5A16A", diameter_mm=diameter_mm, length_mm=length_mm
        )
    )

    # Ceramic housing
    fig.add_trace(
        create_part(
            "ceramic_housing.stl",
            "Ceramic Housing",
            "#E5E1D8", diameter_mm=diameter_mm, length_mm=length_mm
        )
    )

    # Terminal 2
    fig.add_trace(
        create_part(
            "terminal_2.stl",
            "Terminals",
            "#B5A16A", diameter_mm=diameter_mm, length_mm=length_mm
        )
    )

    fig.data[0].legendgroup = "terminals"
    fig.data[2].legendgroup = "terminals"
    fig.data[2].showlegend = False

    # Keep trace order and types stable across all frames.
    intact = create_part(
        "copper_element.stl", f"{material} Fusible Element",
        temperature_color(temperature, melting_temp, material, ambient),
        diameter_mm=diameter_mm, length_mm=length_mm
    )
    intact.visible = not separated
    fig.add_trace(intact)

    for part in create_melted_element(temperature, melting_temp, diameter_mm=diameter_mm, length_mm=length_mm, material=material, ambient=ambient):
        part.visible = separated
        fig.add_trace(part)

    start = len(fig.data)
    add_thermal_glow(fig, temperature, melting_temp, diameter_mm, length_mm, material, ambient)
    for trace in fig.data[start:]:
        trace.visible = not separated

    # Symbolic spark; progress is supplied by the simulation clock.
    vertices, _ = scaled_geometry("copper_element.stl", diameter_mm, length_mm)
    center = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
    active = separated and spark_progress is not None and 0 <= spark_progress < 1
    progress = float(np.clip(spark_progress if active else 0, 0, 1))
    rng = np.random.default_rng(310)
    directions = rng.normal(size=(18, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    tips = center + directions * (1 + 5 * progress)
    tails = center + directions * (0.3 + 3 * progress)
    points = np.stack([tails, tips, np.full_like(tips, np.nan)], axis=1).reshape(-1, 3)
    fig.add_trace(go.Scatter3d(
        x=points[:, 0], y=points[:, 1], z=points[:, 2],
        mode="lines", line=dict(color="#FFCE70", width=4),
        opacity=1-progress, visible=active, showlegend=False,
        hoverinfo="skip", name="Symbolic spark"
    ))

    add_temperature_scale(
        fig,
        melting_temp, material, ambient
    )

    # Determine thermal status
    if separated:

        status = "MELTING ONSET"
        status_color = "#FF4444"

    elif temperature >= ambient + 0.73 * (melting_temp - ambient):

        status = "HIGH TEMPERATURE"
        status_color = "#FF9900"

    elif temperature >= ambient + 0.35 * (melting_temp - ambient):

        status = "ELEVATED TEMPERATURE"
        status_color = "#FF6644"

    else:

        status = "BELOW ELEVATED RANGE"
        status_color = get_material(material)["color"]

    # Fixed bounds include every physical part, regardless of visibility.
    all_vertices = np.concatenate([
        scaled_geometry(filename, diameter_mm, length_mm)[0]
        for filename in ("terminal_1.stl", "terminal_2.stl",
                         "ceramic_housing.stl", "copper_element.stl")
    ])
    low, high = all_vertices.min(axis=0), all_vertices.max(axis=0)
    padding = np.maximum((high - low) * 0.12, 2.0)
    low, high = low - padding, high + padding
    spans = high - low
    ratios = spans / spans.max()

    # Figure appearance
    fig.update_layout(

        title=dict(
            text=f"FuseLab — {material} Thermal CAD Model",
            font=dict(size=18),

            x=0.5,
            xanchor="center"
        ),

        template="plotly_dark",
        paper_bgcolor="#162235",
        plot_bgcolor="#162235",
        font=dict(color="#F1F5F9", size=17),

        height=420,

        margin=dict(
            l=8,
            r=55,
            t=42,
            b=68
        ),

        scene=dict(
            bgcolor="#162235",
            domain=dict(x=[0.02, 0.88], y=[0, 1]),

            aspectmode="manual",
            aspectratio=dict(x=float(ratios[0]), y=float(ratios[1]), z=float(ratios[2])),
            uirevision="fuse_camera",

            xaxis=dict(visible=False, autorange=False, range=[float(low[0]), float(high[0])]),
            yaxis=dict(visible=False, autorange=False, range=[float(low[1]), float(high[1])]),
            zaxis=dict(visible=False, autorange=False, range=[float(low[2]), float(high[2])]),

            camera=dict(
                eye=dict(
                    x=-0.78,
                    y=-0.78,
                    z=0.25
                )
            )
        ),

        legend=dict(
            orientation="h",
            x=0.5, xanchor="center", y=-0.025, yanchor="top", font=dict(size=12), groupclick="togglegroup"
        ),

        annotations=[],
        uirevision="fuse_cad"
    )

    for index, trace in enumerate(fig.data):
        trace.uid = f"fuse_trace_{index}"

    return fig


# ==================================================
# STANDALONE CAD TEST
# ==================================================

if __name__ == "__main__":

    print("FUSELAB - CAD GEOMETRY TEST")
    print("-" * 40)

    for filename in [
        "terminal_1.stl",
        "ceramic_housing.stl",
        "terminal_2.stl",
        "copper_element.stl"
    ]:

        vertices, faces = load_stl(filename)

        print(f"\n{filename}")
        print(f"Vertices: {len(vertices)}")
        print(f"Triangles: {len(faces)}")
        print(f"Minimum coordinates: {vertices.min(axis=0)}")
        print(f"Maximum coordinates: {vertices.max(axis=0)}")

    # Change this value to test thermal visualization
    fig = create_cad_figure(
        temperature=1085,
        separated=True,
        spark_progress=0.3,
        diameter_mm=2.0,
        length_mm=80.0
    )
    fig.show()
