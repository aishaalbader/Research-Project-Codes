# 1. LIBRARY IMPORTS

import numpy as np
import matplotlib.pyplot as plt

import warnings 
warnings.filterwarnings('ignore')

# 2. DIURNAL TIMELINE & METEOROLOGICAL DATA SIMULATION

# Define a 24-hour simulation timeline (from 00:00 to 23:00)
hours = np.arange(24)

# Riyadh (Arid Climate): High ambient temperature with low Relative Humidity (~15-25%)
t_amb_riyadh = 35.5 + 7.5 * np.sin((hours - 9) * np.pi / 12)

# Dammam (Coastal Climate): High ambient temperature with high Relative Humidity (~60-85%)
t_amb_dammam = 35.0 + 5.0 * np.sin((hours - 8) * np.pi / 12)

# 3. PDRC THERMAL PHYSICS & SUB-AMBIENT COOLING MODELING

# Sub-ambient temperature drop (Delta T) is dictated by atmospheric window transparency:
# Riyadh (Dry): High infrared transparency allows maximum sub-ambient cooling (6.0°C to 9.5°C drop)
delta_t_riyadh = 9.5 - 3.5 * np.maximum(0, np.sin((hours - 6) * np.pi / 12))
t_surface_riyadh = t_amb_riyadh - delta_t_riyadh

# Dammam (Humid): Water vapor absorbs infrared radiation, reducing net cooling drop (3.5°C to 5.5°C drop)
delta_t_dammam = 5.5 - 2.0 * np.maximum(0, np.sin((hours - 6) * np.pi / 12))
t_surface_dammam = t_amb_dammam - delta_t_dammam

# 4. PLOTTING DIURNAL THERMAL PROFILES (Matplotlib)

# Create side-by-side comparative subplots for Riyadh and Dammam
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True)

# Subplot 1: Riyadh (Arid / Dry Desert Climate)
ax1.plot(hours, t_amb_riyadh, color='#d55e00', linestyle='--', linewidth=2, label='Ambient Air Temp ($T_{amb}$)')
ax1.plot(hours, t_surface_riyadh, color='#0072b2', linewidth=2.5, label='PDRC Surface Temp ($T_{surf}$)')
ax1.fill_between(hours, t_amb_riyadh, t_surface_riyadh, color='#0072b2', alpha=0.15, label='Free Sub-ambient Cooling Zone')
ax1.set_title('Riyadh (Arid / Dry Desert Climate)', fontsize=11, fontweight='bold', pad=10)
ax1.set_xlabel('Hour of Day (24-h Cycle)')
ax1.set_ylabel('Temperature (°C)')
ax1.set_xticks(np.arange(0, 25, 4))
ax1.set_xticklabels([f'{h:02d}:00' for h in np.arange(0, 25, 4)])
ax1.legend(loc='upper right', fontsize=8.5, frameon=True)

# Subplot 2: Dammam (Humid Coastal Climate)
ax2.plot(hours, t_amb_dammam, color='#d55e00', linestyle='--', linewidth=2, label='Ambient Air Temp ($T_{amb}$)')
ax2.plot(hours, t_surface_dammam, color='#009e73', linewidth=2.5, label='PDRC Surface Temp ($T_{surf}$)')
ax2.fill_between(hours, t_amb_dammam, t_surface_dammam, color='#009e73', alpha=0.15, label='Free Sub-ambient Cooling Zone')
ax2.set_title('Dammam (Humid Coastal Climate)', fontsize=11, fontweight='bold', pad=10)
ax2.set_xlabel('Hour of Day (24-h Cycle)')
ax2.set_xticks(np.range if False else np.arange(0, 25, 4))
ax2.set_xticklabels([f'{h:02d}:00' for h in np.arange(0, 25, 4)])
ax2.legend(loc='upper right', fontsize=8.5, frameon=True)

# Editorial Titles and Metadata
fig.suptitle("High Atmospheric Humidity Suppresses PDRC Sub-Ambient Cooling Drop ($Delta T$)", fontsize=13, fontweight='bold')
plt.figtext(0.5, 0.91, "Simulated 24-hour diurnal roof surface vs. ambient temperatures for Riyadh (Dry) and Dammam (Humid)", ha='center', fontsize=9.5, color='#555555')
plt.figtext(0.01, 0.01, "Source: PDRC Thermal Simulation Model (Literature baseline: Papers #12 & #18)", fontsize=8, style='italic', color='#888888')

plt.tight_layout(rect=[0, 0.03, 1, 0.90])

# 5. SAVE HIGH-RESOLUTION FIGURE

# Export plot as PNG image for embedding into Word Proposal and PowerPoint slides
plt.savefig('riyadh_vs_dammam_thermal_profile.png', dpi=200, bbox_inches='tight')
plt.show()
