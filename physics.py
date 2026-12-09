import numpy as np
from scipy.integrate import solve_ivp
from materials import get_material, DEFAULT_MATERIAL


# ==================================================
# FUSE GEOMETRY AND MATERIAL PROPERTIES
# ==================================================


def fuse_properties(
    diameter=0.001,
    length=0.05,
    density=None,
    cp=None,
    resistivity=None,
    h=50,
    material=DEFAULT_MATERIAL
):
    mat = get_material(material)

    if density is None:
        density = mat["density"]

    if cp is None:
        cp = mat["cp"]

    if resistivity is None:
        resistivity = mat["resistivity"]

    area = np.pi * diameter**2 / 4
    surface_area = np.pi * diameter * length
    volume = area * length

    mass = density * volume
    resistance = resistivity * length / area

    thermal_capacity = mass * cp
    thermal_conductance = h * surface_area
    tau = thermal_capacity / thermal_conductance

    return {
        "area": area,
        "surface_area": surface_area,
        "volume": volume,
        "mass": mass,
        "resistance": resistance,
        "thermal_capacity": thermal_capacity,
        "thermal_conductance": thermal_conductance,
        "tau": tau,
        "material": material,
        "density": density,
        "cp": cp,
        "resistivity": resistivity,
        "melting_temp": mat["melting_temp"],
        "color": mat["color"]
    }



# ==================================================
# TRANSIENT TEMPERATURE SIMULATION
# ==================================================

def simulate_fuse(
    current=60,
    ambient=25,
    duration=60,
    melting_temp=None,
    **kwargs
):
    p = fuse_properties(**kwargs)

    if melting_temp is None:
        melting_temp = p["melting_temp"]

    p["melting_temp"] = melting_temp

    power = current**2 * p["resistance"]
    C = p["thermal_capacity"]
    H = p["thermal_conductance"]

    def energy_balance(t, y):
        T, Q_loss = y

        heat_loss = H * (T - ambient)
        dTdt = (power - heat_loss) / C

        return [dTdt, heat_loss]

    def melting_event(t, y):
        return y[0] - melting_temp

    melting_event.terminal = True
    melting_event.direction = 1

    solution = solve_ivp(
        energy_balance,
        (0, duration),
        [ambient, 0],
        events=melting_event,
        dense_output=True,
        rtol=1e-8,
        atol=1e-9
    )

    time = np.linspace(0, solution.t[-1], 601)
    temperature, heat_loss = solution.sol(time)

    electrical_energy = power * time
    stored_energy = C * (temperature - ambient)

    residual = (
        electrical_energy
        - stored_energy
        - heat_loss
    )

    analytical_temperature = (
        ambient
        + power / H
        * (1 - np.exp(-time / p["tau"]))
    )

    return {
        "time": time,
        "temperature": temperature,
        "analytical_temperature": analytical_temperature,
        "electrical_energy": electrical_energy,
        "stored_energy": stored_energy,
        "heat_loss": heat_loss,
        "energy_residual": residual,
        "power": power,
        "properties": p,
        "melted": len(solution.t_events[0]) > 0
    }


# ==================================================
# TIME-CURRENT CHARACTERISTIC MODEL
# ==================================================

def time_to_melt(
    current,
    ambient=25,
    melting_temp=None,
    **kwargs
):
    p = fuse_properties(**kwargs)

    if melting_temp is None:
        melting_temp = p["melting_temp"]

    power = current**2 * p["resistance"]

    required_power = (
        p["thermal_conductance"]
        * (melting_temp - ambient)
    )

    if power <= required_power:
        return np.inf

    return -p["tau"] * np.log1p(
        -required_power / power
    )


# ==================================================
# INITIAL TEST
# ==================================================

if __name__ == "__main__":

    result = simulate_fuse(current=60)

    print("FUSELAB - PHYSICS ENGINE TEST")
    print("-" * 40)

    print(
        f"Mass: "
        f"{result['properties']['mass'] * 1000:.4f} g"
    )

    print(
        f"Resistance: "
        f"{result['properties']['resistance']:.6f} ohms"
    )

    print(
        f"Heating power: "
        f"{result['power']:.3f} W"
    )

    print(
        f"Time constant: "
        f"{result['properties']['tau']:.3f} s"
    )

    print(
        f"Final temperature: "
        f"{result['temperature'][-1]:.2f} C"
    )

    print(
        f"Maximum energy residual: "
        f"{np.max(np.abs(result['energy_residual'])):.3e} J"
    )

    print(
        f"Maximum analytical error: "
        f"{np.max(np.abs(result['temperature'] - result['analytical_temperature'])):.3e} C"
    )

    print(
        f"Time to melting at 150 A: "
        f"{time_to_melt(150):.3f} s"
    )

    from materials import get_material_names

    print("\nMULTI-MATERIAL SIMULATION TEST")
    print("-" * 75)
    for material in get_material_names():
        result = simulate_fuse(current=60, material=material)
        print(
            f"{material:10s} | "
            f"Peak: {result['temperature'][-1]:8.2f} C | "
            f"Time: {result['time'][-1]:7.3f} s | "
            f"Melted: {result['melted']}"
        )
