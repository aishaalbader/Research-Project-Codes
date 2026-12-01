import numpy as np
import matplotlib.pyplot as plt
from wptherml import TmmDriver


# 1. NumPy 2.x Compatibility Shim for WPTherml v1.1.1

if not hasattr(np, "trapz") and hasattr(np, "trapezoid"):
    np.trapz = np.trapezoid


# 2. Standalone Multilayer PDRC Structure Setup (SiO2/HfO2/Ag)

PDRC_STRUCTURE = {
    "material_list": [
        "Air", "SiO2", "HfO2", "SiO2", "HfO2",
        "SiO2", "HfO2", "SiO2", "Ag", "Air"
    ],
    "thickness_list": [
        0.0, 230e-9, 485e-9, 688e-9, 13e-9,
        73e-9, 34e-9, 54e-9, 200e-9, 0.0
    ],
    "wavelength_list": [300e-9, 60000e-9, 1500],  # 1500 points for fast execution
    "incident_angle": 0.0,
    "polarization": "p",
}

# Create TmmDriver instance once locally
print("Initializing WPTherml optical simulation...")
tmm_sim = TmmDriver(PDRC_STRUCTURE)
print("Optical spectra generated successfully!\n")



# 3. Thermodynamic Energy Balance Helper Functions

def celsius_to_kelvin(temp_c: float) -> float:
    return float(temp_c) + 273.15


def calc_non_radiative_heat_loss(t_surface_k: float, t_ambient_k: float, h_conv: float = 5.0) -> float:
    """Non-radiative conductive & convective heat flux [W/m^2]."""
    return float(h_conv * (t_surface_k - t_ambient_k))


def compute_net_cooling_components(
    t_surface_c: float,
    t_ambient_c: float,
    solar_angle_deg: float = 0.0,
    h_conv: float = 5.0,
    humidity_factor: float = 0.90,
) -> dict:
    """
    Calculate surface energy balance components under AM1.5 solar irradiance [W/m^2]:
      - P_rad: Radiative power emitted by PDRC surface to sky
      - P_atm: Thermal atmospheric radiation absorbed
      - P_sun: AM1.5 solar radiation absorbed
      - P_non_rad: Convective/conductive heat gain/loss
      - P_net: Net daytime cooling power
    """
    t_surf_k = celsius_to_kelvin(t_surface_c)
    t_amb_k = celsius_to_kelvin(t_ambient_c)

    # Set parameters required by WPTherml v1.1.1 before calling compute_cooling()
    tmm_sim.temperature = t_surf_k
    tmm_sim.atmospheric_temperature = t_amb_k
    tmm_sim.solar_angle = float(np.radians(solar_angle_deg))
    tmm_sim.compute_cooling()

    p_rad = float(tmm_sim.radiative_cooling_power)
    p_atm = float(tmm_sim.atmospheric_warming_power)
    p_sun = float(tmm_sim.solar_warming_power)
    p_non_rad = calc_non_radiative_heat_loss(t_surf_k, t_amb_k, h_conv=h_conv)

    # Net energy balance
    p_net = (humidity_factor * (p_rad - p_atm)) - p_sun - p_non_rad

    return {
        "p_rad": p_rad,
        "p_atm": p_atm,
        "p_sun": p_sun,
        "p_non_rad": p_non_rad,
        "p_net": p_net,
    }



# 4. Generate Plot: Surface Energy Balance vs. Temperature Drop (Delta T)

def plot_energy_balance_and_pnet(t_ambient_c: float = 35.0, h_conv: float = 5.0):
    """
    Simulates and plots thermodynamic surface energy balance components and P_net
    as a function of sub-ambient temperature drop Delta T (T_amb - T_s).
    """
    delta_t_range = np.linspace(-2.0, 15.0, 35)  # Delta T from -2°C to 15°C
    p_rad_arr = []
    p_atm_arr = []
    p_sun_arr = []
    p_non_rad_arr = []
    p_net_arr = []

    for dt in delta_t_range:
        t_surf_c = t_ambient_c - dt
        res = compute_net_cooling_components(
            t_surface_c=t_surf_c,
            t_ambient_c=t_ambient_c,
            solar_angle_deg=0.0,  # Peak AM1.5 solar irradiance (0° Zenith)
            h_conv=h_conv,
            humidity_factor=0.90,
        )
        p_rad_arr.append(res["p_rad"])
        p_atm_arr.append(res["p_atm"])
        p_sun_arr.append(res["p_sun"])
        p_non_rad_arr.append(res["p_non_rad"])
        p_net_arr.append(res["p_net"])

    p_rad_arr = np.array(p_rad_arr)
    p_atm_arr = np.array(p_atm_arr)
    p_sun_arr = np.array(p_sun_arr)
    p_non_rad_arr = np.array(p_non_rad_arr)
    p_net_arr = np.array(p_net_arr)

    # Plotting
    plt.figure(figsize=(9, 6))

    plt.plot(delta_t_range, p_rad_arr, label="Emitted Thermal Radiation ($P_{rad}$)", color="#d95f02", linewidth=2)
    plt.plot(delta_t_range, p_atm_arr, label="Absorbed Atmospheric Radiation ($P_{atm}$)", color="#7570b3", linestyle="--")
    plt.plot(delta_t_range, p_sun_arr, label="Absorbed AM1.5 Solar Irradiance ($P_{sun}$)", color="#e7298a", linestyle="-.")
    plt.plot(delta_t_range, p_non_rad_arr, label="Non-Radiative Heat Exchange ($P_{conv+cond}$)", color="#e6ab02", linestyle=":")
    plt.plot(delta_t_range, p_net_arr, label="Net Daytime Cooling Power ($P_{net}$)", color="#1b9e77", linewidth=3)

    plt.axhline(0, color="black", linestyle="-", linewidth=0.8, alpha=0.7)
    
    # Equilibrium point (P_net = 0)
    zero_idx = np.argmin(np.abs(p_net_arr))
    eq_dt = delta_t_range[zero_idx]
    plt.axvline(eq_dt, color="gray", linestyle="--", alpha=0.6, label=f"Stagnation $\Delta T \approx {eq_dt:.1f}^\circ C$")

    plt.title("Thermodynamic Surface Energy Balance & Daytime $P_{net}$ (AM1.5 Solar Irradiance)", fontsize=11, fontweight="bold", pad=12)
    plt.xlabel("Sub-Ambient Temperature Drop $\Delta T = T_{amb} - T_{surf}$ (°C)", fontsize=10)
    plt.ylabel("Heat Flux / Power Density ($W/m^2$)", fontsize=10)
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.legend(loc="upper right", fontsize=8.5, frameon=True)
    plt.tight_layout()

    plt.savefig("pnet_surface_energy_balance_am15.png", dpi=200)
    plt.show()



# 5. Run Execution

if __name__ == "__main__":
    plot_energy_balance_and_pnet(t_ambient_c=35.0, h_conv=5.0)
