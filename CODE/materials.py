
import numpy as np
import matplotlib.pyplot as plt

from wptherml import TmmDriver


# ============================================================
# 1. MATERIAL DATABASE
# ============================================================

MATERIALS = {
    "baseline_multilayer": {
        "name": "SiO2/HfO2 Multilayer with Silver Reflector",

        "material_list": [
            "Air",
            "SiO2",
            "HfO2",
            "SiO2",
            "HfO2",
            "SiO2",
            "HfO2",
            "SiO2",
            "Ag",
            "Air"
        ],

        "thickness_list": [
            0,
            230e-9,
            485e-9,
            688e-9,
            13e-9,
            73e-9,
            34e-9,
            54e-9,
            200e-9,
            0
        ]
    }
}


# ============================================================
# 2. PRICE AND MANUFACTURING INFORMATION
# ============================================================

DEPOSITION_METHOD = "Magnetron sputtering"
PRODUCTION_SCALE = "Industrial"

# Supplier-listed sputtering target prices.
# These are procurement references, NOT prices per m2.

SUPPLIER_TARGET_PRICES = {

    "SiO2": {
        "price_usd": 54.00,
        "size": "1 inch diameter x 0.125 inch",
        "purity": "99.995%",
        "supplier": "Kurt J. Lesker"
    },

    "HfO2": {
        "price_usd": 595.00,
        "size": "2 inch diameter x 0.125 inch",
        "purity": "Supplier listing specification",
        "supplier": "QS Advanced Materials"
    },

    "Ag": {
        "price_usd": 410.00,
        "size": "1 inch diameter x 0.125 inch",
        "purity": "99.99%",
        "supplier": "Kurt J. Lesker"
    }
}


# Preliminary Saudi precision optical coating
# service-price benchmark.
#
# These values are a market benchmark, not a quotation
# for this exact multilayer structure.

COST_BENCHMARK_SAR_M2 = {
    "low": 200.0,
    "central": 400.0,
    "high": 600.0
}


COST_MODEL_SOURCE = {
    "type": "Commercial market benchmark",
    "description": (
        "Saudi precision optical and semiconductor-grade "
        "thin-film coating service benchmark"
    ),
    "price_range_sar_m2": "200-600",
    "status": (
        "Preliminary benchmark; exact manufacturer "
        "quotation not available"
    )
}


# ============================================================
# 3. MATERIAL DENSITIES
# ============================================================

# Approximate bulk densities in g/cm3.

MATERIAL_DENSITIES = {
    "SiO2": 2.648,
    "HfO2": 9.7,
    "Ag": 10.5
}


# ============================================================
# 4. EXTRACT LAYER THICKNESSES
# ============================================================

def get_layer_thicknesses():
    """
    Extract the thickness of each material directly
    from the multilayer simulation structure.

    This prevents the cost model from using thickness
    values different from the optical simulation.
    """

    structure = MATERIALS["baseline_multilayer"]

    material_list = structure["material_list"]
    thickness_list = structure["thickness_list"]

    material_thicknesses = {
        "SiO2": [],
        "HfO2": [],
        "Ag": []
    }

    for material, thickness in zip(
        material_list,
        thickness_list
    ):

        if material in material_thicknesses:
            material_thicknesses[material].append(
                thickness
            )

    return material_thicknesses


# ============================================================
# 5. CALCULATE DEPOSITED MATERIAL MASS
# ============================================================

def calculate_deposited_material_mass():
    """
    Calculate theoretical deposited material mass per m2.

    Formula:

        mass (g/m2) =
        thickness (m) * density (g/cm3) * 1,000,000

    Assumes dense, uniform films and bulk material densities.
    """

    layer_thicknesses = get_layer_thicknesses()

    results = {}

    for material, thicknesses in layer_thicknesses.items():

        total_thickness_m = sum(thicknesses)

        density = MATERIAL_DENSITIES[material]

        mass_per_m2 = (
            total_thickness_m
            * density
            * 1_000_000
        )

        results[material] = {
            "total_thickness_nm": (
                total_thickness_m * 1e9
            ),

            "density_g_cm3": density,

            "mass_g_per_m2": mass_per_m2
        }

    total_mass = sum(
        results[material]["mass_g_per_m2"]
        for material in results
    )

    results["total_mass_g_per_m2"] = total_mass

    return results


# ============================================================
# 6. DISPLAY SUPPLIER TARGET PRICES
# ============================================================

def display_supplier_target_prices():
    """
    Display supplier target prices.

    Important:
    Target prices are not coating prices per square metre.
    """

    print("\nSUPPLIER TARGET PRICE REFERENCES")
    print("=" * 55)

    for material, information in (
        SUPPLIER_TARGET_PRICES.items()
    ):

        print(f"\nMaterial: {material}")

        print(
            f"Price: ${information['price_usd']:.2f}"
        )

        print(
            f"Size: {information['size']}"
        )

        print(
            f"Purity: {information['purity']}"
        )

        print(
            f"Supplier: {information['supplier']}"
        )

    print(
        "\nNote: These are target procurement prices, "
        "not costs per square metre."
    )


# ============================================================
# 7. INDUSTRIAL COATING COST CALCULATOR
# ============================================================

def calculate_industrial_coating_cost(roof_area_m2):
    """
    Estimate the coating-service cost for an industrial
    project using the Saudi precision optical coating
    benchmark.

    The estimate includes a coating-service benchmark.
    Do not add the target prices again, because this
    could double-count material and processing costs.
    """

    if roof_area_m2 <= 0:
        raise ValueError(
            "Roof area must be greater than zero."
        )

    low_price = COST_BENCHMARK_SAR_M2["low"]

    central_price = COST_BENCHMARK_SAR_M2["central"]

    high_price = COST_BENCHMARK_SAR_M2["high"]

    low_total = roof_area_m2 * low_price

    central_total = roof_area_m2 * central_price

    high_total = roof_area_m2 * high_price

    return {

        "material": (
            "SiO2/HfO2/Ag multilayer"
        ),

        "deposition_method": DEPOSITION_METHOD,

        "production_scale": PRODUCTION_SCALE,

        "roof_area_m2": roof_area_m2,

        "estimated_price_per_m2_SAR": {
            "low": low_price,
            "central": central_price,
            "high": high_price
        },

        "estimated_total_cost_SAR": {
            "low": low_total,
            "central": central_total,
            "high": high_total
        },

        "status": (
            "Preliminary market-benchmark estimate; "
            "not a manufacturer quotation."
        )
    }


# ============================================================
# 8. DISPLAY COMPLETE COST REPORT
# ============================================================

def display_industrial_cost_report(roof_area_m2):
    """
    Display material quantities, supplier prices,
    and estimated industrial coating costs.
    """

    print("\n")
    print("=" * 60)
    print("INDUSTRIAL MULTILAYER COST REPORT")
    print("=" * 60)

    print("\nSTRUCTURE INFORMATION")
    print("-" * 60)

    print("Structure: SiO2 / HfO2 / Ag")

    print("Deposition method:", DEPOSITION_METHOD)

    print("Production scale:", PRODUCTION_SCALE)

    # Deposited mass calculations
    masses = calculate_deposited_material_mass()

    print("\nDEPOSITED MATERIAL QUANTITIES")
    print("-" * 60)

    for material in MATERIAL_DENSITIES:

        information = masses[material]

        print(
            f"\n{material}"
        )

        print(
            f"Total thickness: "
            f"{information['total_thickness_nm']:.2f} nm"
        )

        print(
            f"Density: "
            f"{information['density_g_cm3']:.3f} g/cm3"
        )

        print(
            f"Deposited mass: "
            f"{information['mass_g_per_m2']:.4f} g/m2"
        )

    print(
        f"\nTotal deposited mass: "
        f"{masses['total_mass_g_per_m2']:.4f} g/m2"
    )

    # Supplier prices
    display_supplier_target_prices()

    # Industrial coating cost
    estimate = calculate_industrial_coating_cost(
        roof_area_m2
    )

    print("\nINDUSTRIAL COATING COST ESTIMATE")
    print("-" * 60)

    print(
        f"Roof area: {roof_area_m2:.2f} m2"
    )

    print("\nEstimated coating price per m2:")

    for scenario, price in (
        estimate["estimated_price_per_m2_SAR"].items()
    ):

        print(
            f"{scenario.capitalize()}: "
            f"{price:,.2f} SAR/m2"
        )

    print("\nEstimated total coating cost:")

    for scenario, total in (
        estimate["estimated_total_cost_SAR"].items()
    ):

        print(
            f"{scenario.capitalize()}: "
            f"{total:,.2f} SAR"
        )

    print("\nCOST MODEL LIMITATIONS")
    print("-" * 60)

    print(
        "The estimate uses a Saudi precision optical "
        "coating service benchmark."
    )

    print(
        "It is not a confirmed quotation for this "
        "exact multilayer."
    )

    print(
        "Installation, shipping, taxes, and substrate "
        "costs are not separately verified."
    )

    print(
        "\nStatus:",
        estimate["status"]
    )

    return {
        "material_quantities": masses,
        "cost_estimate": estimate
    }


# ============================================================
# 9. SIMULATION SETTINGS
# ============================================================

WAVELENGTH_START = 300e-9
WAVELENGTH_END = 60000e-9

NUMBER_OF_WAVELENGTHS = 5000

INCIDENT_ANGLE = 0

POLARIZATION = "p"

# Solar wavelength range
SOLAR_START = 0.3e-6
SOLAR_END = 2.5e-6

# Infrared atmospheric window
IR_START = 8e-6
IR_END = 13e-6


# ============================================================
# 10. CREATE WPTherml SIMULATION
# ============================================================

def create_simulation(
    material_id="baseline_multilayer"
):
    """
    Create a TmmDriver simulation for the selected structure.
    """

    if material_id not in MATERIALS:
        raise ValueError(
            f"Unknown material ID: {material_id}"
        )

    material = MATERIALS[material_id]

    args = {

        "material_list":
            material["material_list"],

        "thickness_list":
            material["thickness_list"],

        "wavelength_list": [
            WAVELENGTH_START,
            WAVELENGTH_END,
            NUMBER_OF_WAVELENGTHS
        ],

        "incident_angle":
            INCIDENT_ANGLE,

        "polarization":
            POLARIZATION
    }

    return TmmDriver(args)


# ============================================================
# 11. CALCULATE OPTICAL METRICS
# ============================================================

def calculate_optical_metrics(simulation):
    """
    Calculate average solar reflectance and average
    infrared emissivity.

    These are simple wavelength averages, not
    solar-spectrum-weighted values.
    """

    wavelengths = np.asarray(
        simulation.wavelength_array
    )

    reflectivity = np.asarray(
        simulation.reflectivity_array
    )

    transmissivity = np.asarray(
        simulation.transmissivity_array
    )

    emissivity = np.asarray(
        simulation.emissivity_array
    )

    solar_mask = (
        (wavelengths >= SOLAR_START)
        &
        (wavelengths <= SOLAR_END)
    )

    ir_mask = (
        (wavelengths >= IR_START)
        &
        (wavelengths <= IR_END)
    )

    if not np.any(solar_mask):
        raise ValueError(
            "No wavelength points found in solar range."
        )

    if not np.any(ir_mask):
        raise ValueError(
            "No wavelength points found in IR range."
        )

    average_solar_reflectance = np.mean(
        reflectivity[solar_mask]
    )

    average_ir_emissivity = np.mean(
        emissivity[ir_mask]
    )

    return {

        "average_solar_reflectance":
            float(average_solar_reflectance),

        "average_ir_emissivity":
            float(average_ir_emissivity),

        "wavelengths":
            wavelengths,

        "reflectivity":
            reflectivity,

        "transmissivity":
            transmissivity,

        "emissivity":
            emissivity
    }


# ============================================================
# 12. PLOT ALL OPTICAL SPECTRA
# ============================================================

def plot_optical_spectra(
    simulation,
    material_name="Material"
):
    """
    Plot reflectivity, transmissivity, and emissivity.
    """

    wavelengths_um = (
        np.asarray(simulation.wavelength_array)
        * 1e6
    )

    reflectivity = np.asarray(
        simulation.reflectivity_array
    )

    transmissivity = np.asarray(
        simulation.transmissivity_array
    )

    emissivity = np.asarray(
        simulation.emissivity_array
    )

    fig, axes = plt.subplots(
        3,
        1,
        figsize=(10, 12),
        sharex=True
    )

    axes[0].plot(
        wavelengths_um,
        reflectivity
    )

    axes[0].set_ylabel("Reflectivity")

    axes[0].set_title(
        f"{material_name}: Reflectivity"
    )

    axes[0].grid(True)

    axes[1].plot(
        wavelengths_um,
        transmissivity
    )

    axes[1].set_ylabel("Transmissivity")

    axes[1].set_title(
        f"{material_name}: Transmissivity"
    )

    axes[1].grid(True)

    axes[2].plot(
        wavelengths_um,
        emissivity
    )

    axes[2].set_ylabel("Emissivity")

    axes[2].set_xlabel(
        "Wavelength (µm)"
    )

    axes[2].set_title(
        f"{material_name}: Emissivity"
    )

    axes[2].grid(True)

    plt.tight_layout()

    plt.show()


# ============================================================
# 13. PLOT INFRARED EMISSIVITY
# ============================================================

def plot_ir_emissivity(
    simulation,
    material_name="Material"
):
    """
    Plot emissivity in the 8-13 µm range.
    """

    wavelengths_um = (
        np.asarray(simulation.wavelength_array)
        * 1e6
    )

    emissivity = np.asarray(
        simulation.emissivity_array
    )

    mask = (
        (wavelengths_um >= 8)
        &
        (wavelengths_um <= 13)
    )

    plt.figure(figsize=(9, 5))

    plt.plot(
        wavelengths_um[mask],
        emissivity[mask]
    )

    plt.xlabel("Wavelength (µm)")

    plt.ylabel("Emissivity")

    plt.title(
        f"{material_name}: IR Emissivity (8-13 µm)"
    )

    plt.grid(True)

    plt.tight_layout()

    plt.show()


# ============================================================
# 14. PLOT SOLAR REFLECTIVITY
# ============================================================

def plot_solar_reflectivity(
    simulation,
    material_name="Material"
):
    """
    Plot reflectivity in the 0.3-2.5 µm range.
    """

    wavelengths_um = (
        np.asarray(simulation.wavelength_array)
        * 1e6
    )

    reflectivity = np.asarray(
        simulation.reflectivity_array
    )

    mask = (
        (wavelengths_um >= 0.3)
        &
        (wavelengths_um <= 2.5)
    )

    plt.figure(figsize=(9, 5))

    plt.plot(
        wavelengths_um[mask],
        reflectivity[mask]
    )

    plt.xlabel("Wavelength (µm)")

    plt.ylabel("Reflectivity")

    plt.title(
        f"{material_name}: Solar Reflectivity"
    )

    plt.grid(True)

    plt.tight_layout()

    plt.show()


# ============================================================
# 15. THICKNESS STUDY
# ============================================================

def thickness_study():
    """
    Study the effect of the first SiO2 layer thickness
    on solar reflectance and IR emissivity.
    """

    thickness_values_nm = [
        100,
        150,
        200,
        230,
        250,
        300,
        350
    ]

    solar_results = []

    ir_results = []

    baseline_material = MATERIALS[
        "baseline_multilayer"
    ]

    print("\nTHICKNESS STUDY")
    print("=" * 55)

    for thickness_nm in thickness_values_nm:

        modified_thicknesses = list(
            baseline_material["thickness_list"]
        )

        modified_thicknesses[1] = (
            thickness_nm * 1e-9
        )

        args = {

            "material_list":
                baseline_material["material_list"],

            "thickness_list":
                modified_thicknesses,

            "wavelength_list": [
                WAVELENGTH_START,
                WAVELENGTH_END,
                NUMBER_OF_WAVELENGTHS
            ],

            "incident_angle":
                INCIDENT_ANGLE,

            "polarization":
                POLARIZATION
        }

        simulation = TmmDriver(args)

        metrics = calculate_optical_metrics(
            simulation
        )

        solar_results.append(
            metrics["average_solar_reflectance"]
        )

        ir_results.append(
            metrics["average_ir_emissivity"]
        )

        print(
            f"Thickness: {thickness_nm} nm | "
            f"Solar reflectance: "
            f"{metrics['average_solar_reflectance']:.4f} | "
            f"IR emissivity: "
            f"{metrics['average_ir_emissivity']:.4f}"
        )

    # IR emissivity plot
    plt.figure(figsize=(8, 5))

    plt.plot(
        thickness_values_nm,
        ir_results,
        marker="o"
    )

    plt.xlabel(
        "First SiO2 Layer Thickness (nm)"
    )

    plt.ylabel(
        "Average IR Emissivity"
    )

    plt.title(
        "Effect of SiO2 Thickness on IR Emissivity"
    )

    plt.grid(True)

    plt.tight_layout()

    plt.show()

    # Solar reflectance plot
    plt.figure(figsize=(8, 5))

    plt.plot(
        thickness_values_nm,
        solar_results,
        marker="o"
    )

    plt.xlabel(
        "First SiO2 Layer Thickness (nm)"
    )

    plt.ylabel(
        "Average Solar Reflectance"
    )

    plt.title(
        "Effect of SiO2 Thickness on Solar Reflectance"
    )

    plt.grid(True)

    plt.tight_layout()

    plt.show()

    return {

        "thickness_nm":
            thickness_values_nm,

        "solar_reflectance":
            solar_results,

        "ir_emissivity":
            ir_results
    }


# ============================================================
# 16. RUN BASELINE SIMULATION
# ============================================================

def run_baseline():
    """
    Run the baseline optical simulation and display
    its calculated optical properties.
    """

    material_id = "baseline_multilayer"

    material_name = MATERIALS[
        material_id
    ]["name"]

    simulation = create_simulation(
        material_id
    )

    metrics = calculate_optical_metrics(
        simulation
    )

    print("\nBASELINE SIMULATION RESULTS")
    print("=" * 55)

    print("Material:", material_name)

    print(
        "Average Solar Reflectance (0.3-2.5 µm):",
        f"{metrics['average_solar_reflectance']:.4f}"
    )

    print(
        "Average IR Emissivity (8-13 µm):",
        f"{metrics['average_ir_emissivity']:.4f}"
    )

    plot_optical_spectra(
        simulation,
        material_name
    )

    plot_ir_emissivity(
        simulation,
        material_name
    )

    plot_solar_reflectivity(
        simulation,
        material_name
    )

    return simulation, metrics


# ============================================================
# 17. MAIN PROGRAM
# ============================================================

if __name__ == "__main__":

    # 1. Run optical simulation
    baseline, baseline_metrics = run_baseline()

    # 2. Run thickness study
    thickness_results = thickness_study()

    # 3. Run industrial cost report
    # Example roof area: 100 m2
    cost_report = display_industrial_cost_report(
        roof_area_m2=100
    )
