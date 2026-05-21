"""
Radial profiles of H2 mass fraction at four axial stations — Case 3 (20% H2).
Stations: z = 0.4, 0.6, 0.8, 1.2 m
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from solver_core import build_diffusivity_field, run_solver
import os

# ── Solver config (Case 3) ────────────────────────────────────────────────────
D1 = 0.080; R = D1 / 2          # outer radius = 40 mm
D2 = 0.025; R_H2 = D2 / 2       # H2 pipe radius = 12.5 mm
L_TOTAL = 1.350
Z_CAV_START = 0.400
Z_CAV_END   = 0.600
V_NG        = 8.0
D_MOL       = 6.1e-5
SC_T        = 0.7
NU_TURB     = 3.5e-4
D_TURB_BASE = NU_TURB / SC_T
C_SWIRL     = 12.0
C_TARGET    = 0.0264
NR, NZ      = 80, 220

AREA_FRAC    = (R_H2 / R) ** 2
C_INLET_CORE = min(C_TARGET / AREA_FRAC, 1.0)

r = np.linspace(0, R, NR)
z = np.linspace(0, L_TOTAL, NZ)

print("Running Case 3 solver...")
D_field = build_diffusivity_field(z, Z_CAV_START, Z_CAV_END, D_MOL, D_TURB_BASE, C_SWIRL)
c, _ = run_solver(NR, NZ, r, z, D_field, V_NG, C_INLET_CORE, R_H2, print_progress=False)
print("Done.")

# ── Stations ──────────────────────────────────────────────────────────────────
stations = [
    (0.40, "(a)  z = 0.40 m  —  Cavity entrance\nStrongly stratified core-annulus"),
    (0.60, "(b)  z = 0.60 m  —  Cavity exit\nBroadened, partially mixed"),
    (0.80, "(c)  z = 0.80 m  —  Downstream\nNear-uniform, small residual gradient"),
    (1.20, "(d)  z = 1.20 m  —  Near outlet\nEssentially flat profile"),
]

r_mm = r * 1000   # convert to mm

# ── Compute area-weighted mean at each station ────────────────────────────────
def area_mean(profile, r_arr):
    return np.trapz(profile * r_arr, r_arr) / np.trapz(r_arr, r_arr)

# ── Plot ──────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 10))
fig.patch.set_facecolor('white')

gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.42, wspace=0.32)

colors    = ['#1565c0', '#e65100', '#2e7d32', '#6a1b9a']
fill_clrs = ['#e3f2fd', '#fff3e0', '#e8f5e9', '#f3e5f5']

for idx, (z_target, subtitle) in enumerate(stations):
    row, col = divmod(idx, 2)
    ax = fig.add_subplot(gs[row, col])

    # Find nearest z index
    k = int(np.argmin(np.abs(z - z_target)))
    z_actual = z[k] * 1000  # mm

    profile  = c[:, k]
    c_mean   = area_mean(profile, r)
    c_max    = profile.max()
    c_min    = profile.min()
    dev_pct  = (c_max - c_min) / c_mean * 100

    color    = colors[idx]
    fill_clr = fill_clrs[idx]

    # Profile curve
    ax.plot(profile, r_mm, color=color, linewidth=2.5, zorder=3)

    # Fill between profile and mean
    ax.fill_betweenx(r_mm, c_mean, profile,
                     where=(profile >= c_mean),
                     alpha=0.25, color=color, zorder=2)
    ax.fill_betweenx(r_mm, profile, c_mean,
                     where=(profile < c_mean),
                     alpha=0.15, color=color, zorder=2)

    # Target concentration line
    ax.axvline(C_TARGET, color='black', linewidth=1.2, linestyle='--',
               label=f'c_target = {C_TARGET:.4f}', zorder=4)

    # Area-weighted mean line
    ax.axvline(c_mean, color=color, linewidth=1.0, linestyle=':',
               alpha=0.8, label=f'c_mean = {c_mean:.4f}', zorder=4)

    # H2 pipe radius marker
    ax.axhline(R_H2 * 1000, color='#c62828', linewidth=1.0,
               linestyle='-.', alpha=0.7, label=f'H2 pipe wall (r = {R_H2*1000:.1f} mm)')

    # Annotations
    ax.text(0.97, 0.96, f'Peak dev: {dev_pct:.1f}%\nfrom mean',
            transform=ax.transAxes, ha='right', va='top',
            fontsize=8.5, color=color, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor=fill_clr,
                      edgecolor=color, lw=1))

    ax.text(0.97, 0.04, f'z = {z_actual:.0f} mm  ({z_actual/80:.2f} D)',
            transform=ax.transAxes, ha='right', va='bottom',
            fontsize=8, color='#444')

    # Axis formatting
    ax.set_xlabel('H2 Mass Fraction  c  [-]', fontsize=10)
    ax.set_ylabel('Radial position  r  (mm)', fontsize=10)
    ax.set_ylim(0, R * 1000)
    ax.set_xlim(-0.001, max(C_INLET_CORE * 1.05, C_TARGET * 1.1))
    ax.set_title(subtitle, fontsize=10, fontweight='bold', color=color, pad=6)
    ax.grid(True, linestyle=':', alpha=0.4)
    ax.tick_params(labelsize=9)
    ax.legend(fontsize=7.5, loc='lower left', framealpha=0.9)

    # Zone shading labels on y-axis
    ax.axhspan(0, R_H2*1000, alpha=0.06, color='#c62828')
    ax.axhspan(R_H2*1000, R*1000, alpha=0.04, color='#1565c0')
    if idx == 0:
        ax.text(-0.0005, R_H2*500/1000*1000*0.5, 'H2\ncore',
                ha='right', va='center', fontsize=7, color='#c62828',
                transform=ax.get_yaxis_transform())

# ── Overall title ─────────────────────────────────────────────────────────────
fig.suptitle(
    "Radial Profiles of H2 Mass Fraction at Four Axial Stations\n"
    "Case 3 — 20% H2  |  C_SWIRL = 12.0  |  c_target = 0.0264",
    fontsize=13, fontweight='bold', color='#1a237e', y=1.01)

out_path = os.path.join("Deliverables", "03_Plots", "Fig_RadialProfiles_Case3.png")
plt.savefig(out_path, dpi=260, bbox_inches='tight', facecolor='white')
print(f"Saved: {out_path}")
plt.show()
