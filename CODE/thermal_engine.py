%matplotlib inline
import numpy as np
import matplotlib.pyplot as plt
from wptherml import TmmDriver

# Fix np.trapz compatibility for WPTherml v1.1.1 with NumPy 2.x
if not hasattr(np, "trapz") and hasattr(np, "trapezoid"):
    np.trapz = np.trapezoid

# Multilayer PDRC structure and simulation settings
PDRC_STRUCTURE = {
    "material_list": [
        "Air", "SiO2", "HfO2", "SiO2", "HfO2",
        "SiO2", "HfO2", "SiO2", "Ag", "Air"
    ],
    "thickness_list": [
        0.0, 230e-9, 485e-9, 688e-9, 13e-9,
        73e-9, 34e-9, 54e-9, 200e-9, 0.0
    ],
    "wavelength_list": [300e-9, 60000e-9, 600],
    "incident_angle": 0.0,
    "polarization": "p",
}


print("Initializing WPTherml optical simulation engine...")
tmm_sim = TmmDriver(PDRC_STRUCTURE)  # Build optical model once
print("Optical spectra generated successfully!\n")


def celsius_to_kelvin(temp_c: float) -> float:
    """Convert Celsius to Kelvin."""
    return float(temp_c) + 273.15


def plot_energy_balance_and_pnet(t_ambient_c: float = 35.0, h_conv: float = 5.0):
    """Compute and plot surface energy balance components and net cooling power P_net."""
    delta_t_range = np.linspace(-2.0, 15.0, 7)  # Range of sub-ambient temperature drops [C]

    p_rad_arr, p_atm_arr, p_sun_arr, p_non_rad_arr, p_net_arr = [], [], [], [], []
    t_amb_k = celsius_to_kelvin(t_ambient_c)

    for idx, dt in enumerate(delta_t_range):
        print(f"Computing point {idx + 1}/{len(delta_t_range)} (Delta T = {dt:.1f} C)...")
        t_surf_c = t_ambient_c - dt
        t_surf_k = celsius_to_kelvin(t_surf_c)

        # Set required WPTherml cooling inputs and run calculation
        tmm_sim.temperature = t_surf_k
        tmm_sim.atmospheric_temperature = t_amb_k
        tmm_sim.solar_angle = 0.0
        tmm_sim.compute_cooling()

        # Extract radiative and solar heat terms [W/m^2]
        p_rad = float(tmm_sim.radiative_cooling_power)
        p_atm = float(tmm_sim.atmospheric_warming_power)
        p_sun = float(tmm_sim.solar_warming_power)

        # Non-radiative heat flux and net cooling power balance [W/m^2]
        p_non_rad = float(h_conv * (t_surf_k - t_amb_k))
        p_net = 0.90 * (p_rad - p_atm) - p_sun - p_non_rad

        p_rad_arr.append(p_rad)
        p_atm_arr.append(p_atm)
        p_sun_arr.append(p_sun)
        p_non_rad_arr.append(p_non_rad)
        p_net_arr.append(p_net)

    # Convert lists to NumPy arrays for plotting
    p_rad_arr = np.array(p_rad_arr)
    p_atm_arr = np.array(p_atm_arr)
    p_sun_arr = np.array(p_sun_arr)
    p_non_rad_arr = np.array(p_non_rad_arr)
    p_net_arr = np.array(p_net_arr)

    plt.figure(figsize=(9.5, 6))
    plt.plot(delta_t_range, p_rad_arr, label="Emitted Thermal Radiation ($P_{rad}$)", color="#d95f02", linewidth=2)
    plt.plot(delta_t_range, p_atm_arr, label="Absorbed Atmospheric Radiation ($P_{atm}$)", color="#7570b3", linestyle="--")
    plt.plot(delta_t_range, p_sun_arr, label="Absorbed Solar Irradiance ($P_{sun}$)", color="#e7298a", linestyle="-.")
    plt.plot(delta_t_range, p_non_rad_arr, label="Non-Radiative Heat Exchange ($P_{conv+cond}$)", color="#e6ab02", linestyle=":")
    plt.plot(delta_t_range, p_net_arr, label="Net Daytime Cooling Power ($P_{net}$)", color="#1b9e77", linewidth=3)

    plt.axhline(0, color="black", linestyle="-", linewidth=0.8, alpha=0.7)  # Zero power reference line
    zero_idx = np.argmin(np.abs(p_net_arr))  # Closest point to P_net = 0
    eq_dt = delta_t_range[zero_idx]
    plt.axvline(eq_dt, color="gray", linestyle="--", alpha=0.6, label=f"Stagnation $\\Delta T \\approx {eq_dt:.1f}^\\circ C$")

    plt.title("Thermodynamic Surface Energy Balance & Daytime $P_{net}$", fontsize=11, fontweight="bold", pad=12)
    plt.xlabel("Sub-Ambient Temperature Drop $\\Delta T = T_{amb} - T_{surf}$ (°C)", fontsize=10)
    plt.ylabel("Heat Flux / Power Density ($W/m^2$)", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(loc="upper right", fontsize=8.5, frameon=True)
    plt.tight_layout()
    plt.savefig("pnet_surface_energy_balance_am15.png", dpi=200, bbox_inches="tight")  # Save figure to disk
    plt.show()


plot_energy_balance_and_pnet(t_ambient_c=35.0, h_conv=5.0)
