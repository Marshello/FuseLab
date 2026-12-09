
# ==================================================
# FUSELAB - MATERIAL PROPERTY DATABASE
# ==================================================
#
# Source:
# Siewert, T., Liu, S., Smith, D. R., & Madeni, J. C.
# (2002). Properties of Lead-Free Solders, Release 4.0.
# NIST and Colorado School of Mines.
# Table 2.2.5, PDF page 37.
#
# Reference conditions:
# Density:                20 C
# Specific heat capacity: 25 C
# Electrical resistivity: 20 C
#
# All properties are expressed in SI units,
# except melting temperature, which is in Celsius.
# ==================================================

MATERIAL_SOURCE = (
    "Siewert et al. (2002). Properties of Lead-Free "
    "Solders, Release 4.0. NIST and Colorado School "
    "of Mines. Table 2.2.5."
)

MATERIAL_SOURCE_URL = (
    "https://www.metallurgy.nist.gov/solder/"
    "NIST_LeadfreeSolder_v4.pdf#page=37"
)

DEFAULT_MATERIAL = "Copper"

MATERIALS = {
    "Copper": {
        "symbol": "Cu",
        "density": 8920,
        "cp": 385.2,
        "resistivity": 1.69e-8,
        "melting_temp": 1084.90,
        "color": "#B87333"
    },

    "Aluminum": {
        "symbol": "Al",
        "density": 2702,
        "cp": 902.1,
        "resistivity": 2.62e-8,
        "melting_temp": 660.46,
        "color": "#BFC5CC"
    },

    "Silver": {
        "symbol": "Ag",
        "density": 10500,
        "cp": 236.3,
        "resistivity": 1.62e-8,
        "melting_temp": 961.93,
        "color": "#E3E4E5"
    },

    "Gold": {
        "symbol": "Au",
        "density": 19300,
        "cp": 127.5,
        "resistivity": 2.40e-8,
        "melting_temp": 1064.40,
        "color": "#FFD700"
    },

    "Zinc": {
        "symbol": "Zn",
        "density": 7140,
        "cp": 383.3,
        "resistivity": 6.00e-8,
        "melting_temp": 419.58,
        "color": "#8A9BA8"
    },

    "Tin": {
        "symbol": "Sn",
        "density": 7310,
        "cp": 222.1,
        "resistivity": 1.14e-7,
        "melting_temp": 231.97,
        "color": "#A9ADB4"
    }
}


# ==================================================
# MATERIAL ACCESS FUNCTIONS
# ==================================================

def get_material(name=DEFAULT_MATERIAL):

    if name not in MATERIALS:
        raise ValueError(f"Unknown material: {name}")

    return MATERIALS[name].copy()


def get_material_names():

    return list(MATERIALS.keys())


# ==================================================
# DATABASE TEST
# ==================================================

if __name__ == "__main__":

    print("FUSELAB - MATERIAL DATABASE")
    print("-" * 50)

    for name, properties in MATERIALS.items():

        print(f"\n{name} ({properties['symbol']})")
        print(f"Density: {properties['density']} kg/m^3")
        print(f"Specific heat: {properties['cp']} J/(kg K)")
        print(f"Resistivity: {properties['resistivity']:.3e} ohm m")
        print(f"Melting point: {properties['melting_temp']} C")

    print("\nSource:")
    print(MATERIAL_SOURCE)
    print(MATERIAL_SOURCE_URL)
