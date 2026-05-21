"""
Fig A: Computational grid structure — (a) r-z domain, (b) radial resolution analysis
Fig B: Resolution sensitivity check (not GCI) — L95 and I_M vs cell count
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import os

OUT = os.path.join("Deliverables", "03_Plots")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE A — Grid structure
# ═══════════════════════════════════════════════════════════════════════════════
fig_a, axes = plt.subplots(1, 2, figsize=(14, 5.5),
                            gridspec_kw={'width_ratios': [1.7, 1]})
fig_a.patch.set_facecolor('white')

# ── Panel (a): r-z domain ────────────────────────────────────────────────────
ax = axes[0]

NR, NZ = 80, 220
R_m  = 0.040   # m
L_m  = 1.350   # m
ZC1  = 0.400
ZC2  = 0.600

r = np.linspace(0, R_m, NR)
z = np.linspace(0, L_m, NZ)

# Draw every 4th grid line for clarity
step_r = 4
step_z = 4

# Horizontal lines (r = const)
for i in range(0, NR, step_r):
    ax.plot([0, L_m*1000], [r[i]*1000, r[i]*1000],
            color='#90a4ae', linewidth=0.5, alpha=0.7)

# Vertical lines (z = const)
for j in range(0, NZ, step_z):
    ax.plot([z[j]*1000, z[j]*1000], [0, R_m*1000],
            color='#90a4ae', linewidth=0.5, alpha=0.7)

# Cavity zone shading
cav = mpatches.FancyBboxPatch((ZC1*1000, 0), (ZC2-ZC1)*1000, R_m*1000,
                               boxstyle="square,pad=0", linewidth=0,
                               facecolor='#ffe0b2', alpha=0.55, zorder=2)
ax.add_patch(cav)
ax.text((ZC1+ZC2)/2*1000, R_m*1000*0.5,
        "Cavity zone\nz = 400–600 mm\nC_SWIRL × D_turb",
        ha='center', va='center', fontsize=8.5, color='#e65100',
        fontweight='bold', zorder=3)

# H2 pipe region shading
h2_pipe = mpatches.FancyBboxPatch((0, 0), ZC1*1000, 12.5,
                                   boxstyle="square,pad=0", linewidth=0,
                                   facecolor='#ffcdd2', alpha=0.35, zorder=2)
ax.add_patch(h2_pipe)

# Boundary labels
ax.text(675, R_m*1000+1.5, "Wall  —  no-slip, dC/dn = 0",
        ha='center', fontsize=8.5, color='#37474f')
ax.plot([0, L_m*1000], [R_m*1000, R_m*1000], color='#37474f', lw=2.5)
ax.plot([0, L_m*1000], [0, 0], color='#37474f', lw=1.5, linestyle='--')
ax.text(675, -2.5, "Symmetry axis  (r = 0)", ha='center',
        fontsize=8.5, color='#555', style='italic')

# Dimension annotations
ax.annotate("", xy=(0, -5.5), xytext=(L_m*1000, -5.5),
            arrowprops=dict(arrowstyle='<->', color='black', lw=1.2))
ax.text(L_m*1000/2, -7.0, "L = 1350 mm  (NZ = 220,  Δz = 6.1 mm)",
        ha='center', fontsize=8.5, fontweight='bold')
ax.plot([0, 0], [-4.5, -6.5], color='black', lw=1)
ax.plot([L_m*1000, L_m*1000], [-4.5, -6.5], color='black', lw=1)

ax.annotate("", xy=(-25, 0), xytext=(-25, R_m*1000),
            arrowprops=dict(arrowstyle='<->', color='#37474f', lw=1.2))
ax.text(-50, R_m*500, "R = 40 mm\n(NR=80\nΔr=0.5mm)",
        ha='center', va='center', fontsize=8, color='#37474f', rotation=90)
ax.plot([-18, -32], [0, 0], color='#37474f', lw=1)
ax.plot([-18, -32], [R_m*1000, R_m*1000], color='#37474f', lw=1)

# H2 pipe label
ax.annotate("H2 pipe  (r = 12.5 mm)",
            xy=(200, 12.5), xytext=(200, 26),
            ha='center', fontsize=8, color='#c62828',
            arrowprops=dict(arrowstyle='->', color='#c62828', lw=1.2))

ax.set_xlim(-80, L_m*1000+30)
ax.set_ylim(-10, R_m*1000+8)
ax.set_xlabel("Axial distance  z  (mm)", fontsize=11)
ax.set_ylabel("Radial distance  r  (mm)", fontsize=11)
ax.set_title("(a)  2D Axisymmetric Computational Grid\n"
             "Uniform 80 × 220 = 17,600 cells  |  Grid lines shown every 4th",
             fontsize=10.5, fontweight='bold', pad=8)
ax.set_aspect('equal')
ax.tick_params(labelsize=9)

# ── Panel (b): Radial resolution analysis ────────────────────────────────────
ax2 = axes[1]

D_eff_base  = 6.1e-5 + 5.0e-4   # outside cavity
D_eff_cav   = 6.1e-5 + 12.0*5.0e-4  # inside cavity (C_SWIRL=12)
V_NG        = 8.0

z_vals_mm   = np.array([200, 400, 500, 600, 900, 1200])
D_vals      = np.array([D_eff_base, D_eff_base, D_eff_cav, D_eff_cav,
                        D_eff_base, D_eff_base])
delta_r_mm  = np.sqrt(D_vals * (z_vals_mm*1e-3) / V_NG) * 1000

delta_r_cav   = np.sqrt(D_eff_cav   * 0.5 / V_NG) * 1000
delta_r_base  = np.sqrt(D_eff_base  * 1.0 / V_NG) * 1000

z_plot = np.linspace(0, 1350, 300)
D_plot = np.where((z_plot >= 400) & (z_plot <= 600), D_eff_cav, D_eff_base)
delta_plot = np.sqrt(D_plot * (z_plot*1e-3+1e-6) / V_NG) * 1000

ax2.plot(z_plot, delta_plot, color='#1565c0', lw=2.2,
         label='Diffusion length  $\\delta_r = \\sqrt{D_{eff}\\, z / V}$')
ax2.axhspan(0, 0.507, alpha=0.18, color='#d62728',
            label='Cell size  $\\Delta r = 0.51$ mm')
ax2.axhline(0.507, color='#d62728', lw=1.5, linestyle='--')

# 4-cell resolution band
ax2.axhspan(0, 0.507*4, alpha=0.08, color='#2e7d32')
ax2.axhline(0.507*4, color='#2e7d32', lw=1.2, linestyle=':',
            label='4 × $\\Delta r$ = 2.0 mm  (min resolution)')

# Annotations
ax2.axvspan(400, 600, alpha=0.12, color='#ffe0b2')
ax2.text(500, 0.25, 'Cavity\nzone', ha='center', fontsize=8,
         color='#e65100', fontweight='bold')

# Key values
ax2.annotate(f'$\\delta_r$ ≈ {delta_r_cav:.1f} mm at cavity\n~{delta_r_cav/0.507:.0f} cells resolution',
             xy=(500, delta_r_cav), xytext=(700, delta_r_cav+1.5),
             fontsize=8, color='#1565c0',
             arrowprops=dict(arrowstyle='->', color='#1565c0', lw=1.2))

ax2.annotate(f'$\\delta_r$ ≈ {delta_r_base:.1f} mm at outlet\n~{delta_r_base/0.507:.0f} cells resolution',
             xy=(1200, delta_r_base), xytext=(850, delta_r_base+1.5),
             fontsize=8, color='#1565c0',
             arrowprops=dict(arrowstyle='->', color='#1565c0', lw=1.2))

ax2.set_xlabel("Axial distance  z  (mm)", fontsize=11)
ax2.set_ylabel("Characteristic diffusion length  $\\delta_r$  (mm)", fontsize=10)
ax2.set_title("(b)  Radial Resolution Analysis\n"
              "Diffusion length vs cell size along mixer",
              fontsize=10.5, fontweight='bold', pad=8)
ax2.set_xlim(0, 1350)
ax2.set_ylim(0, 8)
ax2.legend(fontsize=8, loc='upper left', framealpha=0.92)
ax2.grid(True, linestyle=':', alpha=0.4)
ax2.tick_params(labelsize=9)

fig_a.suptitle(
    "Computational Grid Structure  —  2D Axisymmetric Species Transport Model",
    fontsize=12, fontweight='bold', color='#1a237e', y=1.01)

plt.tight_layout(pad=1.5)
out_a = os.path.join(OUT, "Fig_Grid_Structure.png")
fig_a.savefig(out_a, dpi=260, bbox_inches='tight', facecolor='white')
print(f"Saved: {out_a}")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE B — Resolution sensitivity check
# ═══════════════════════════════════════════════════════════════════════════════
# Actual solver output from four grid sizes
labels  = ["Coarse\n40×110\n4,400 cells",
           "Medium\n60×165\n9,900 cells",
           "Fine\n80×220\n17,600 cells",
           "Very Fine\n120×330\n39,600 cells"]
n_cells = [4400, 9900, 17600, 39600]
L95_mm  = [850.9, 768.9, 684.9, 687.4]
IM_out  = [0.9532, 0.9555, 0.9578, 0.9578]
dr_mm   = [1.03, 0.68, 0.51, 0.34]

selected = 2   # Fine grid index

fig_b, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(13, 5.5))
fig_b.patch.set_facecolor('white')

x = np.arange(len(labels))
bar_colors = ['#90a4ae', '#78909c', '#1565c0', '#bbdefb']
edge_colors = ['#546e7a', '#546e7a', '#0d47a1', '#90a4ae']

# ── Left: L95 ──────────────────────────────────────────────────────────────
bars = ax_l.bar(x, L95_mm, color=bar_colors, edgecolor=edge_colors,
                linewidth=1.2, width=0.55, zorder=3)
bars[selected].set_linewidth(2.5)

# Reference line = very fine value
ax_l.axhline(L95_mm[-1], color='#d62728', lw=1.5, linestyle='--',
             label=f'Very Fine reference  ({L95_mm[-1]:.1f} mm)', zorder=4)

# Difference annotations
for i, (bar, val) in enumerate(zip(bars, L95_mm)):
    diff = abs(val - L95_mm[-1])
    pct  = diff / L95_mm[-1] * 100
    tag  = f'{val:.1f} mm' if i == selected else f'{val:.1f} mm\n({pct:.1f}% diff)'
    ax_l.text(bar.get_x() + bar.get_width()/2,
              bar.get_height() + 8,
              tag, ha='center', va='bottom', fontsize=8.5,
              color='#0d47a1' if i == selected else '#444',
              fontweight='bold' if i == selected else 'normal')

ax_l.set_xticks(x)
ax_l.set_xticklabels(labels, fontsize=8.5)
ax_l.set_ylabel("Mixing Length  L95  (mm)", fontsize=11)
ax_l.set_ylim(600, 940)
ax_l.set_title("(a)  L95 vs Grid Resolution", fontsize=11, fontweight='bold')
ax_l.legend(fontsize=9, framealpha=0.92)
ax_l.grid(True, axis='y', linestyle=':', alpha=0.4, zorder=0)

# Selected grid annotation
ax_l.annotate("Selected\ngrid",
              xy=(x[selected], L95_mm[selected]),
              xytext=(x[selected]+0.45, L95_mm[selected]+60),
              fontsize=9, color='#0d47a1', fontweight='bold',
              arrowprops=dict(arrowstyle='->', color='#0d47a1', lw=1.5))

# ── Right: I_M ─────────────────────────────────────────────────────────────
bars2 = ax_r.bar(x, IM_out, color=bar_colors, edgecolor=edge_colors,
                 linewidth=1.2, width=0.55, zorder=3)
bars2[selected].set_linewidth(2.5)

ax_r.axhline(IM_out[-1], color='#d62728', lw=1.5, linestyle='--',
             label=f'Very Fine reference  ({IM_out[-1]:.4f})', zorder=4)
ax_r.axhline(0.95, color='black', lw=1.2, linestyle=':',
             label='I_M = 0.95 target', zorder=4)

for i, (bar, val) in enumerate(zip(bars2, IM_out)):
    diff = abs(val - IM_out[-1])
    tag  = f'{val:.4f}' if i == selected else f'{val:.4f}\n(Δ={diff:.4f})'
    ax_r.text(bar.get_x() + bar.get_width()/2,
              bar.get_height() + 0.0003,
              tag, ha='center', va='bottom', fontsize=8.5,
              color='#0d47a1' if i == selected else '#444',
              fontweight='bold' if i == selected else 'normal')

ax_r.set_xticks(x)
ax_r.set_xticklabels(labels, fontsize=8.5)
ax_r.set_ylabel("Outlet Mixing Intensity  I_M  (–)", fontsize=11)
ax_r.set_ylim(0.945, 0.965)
ax_r.set_title("(b)  Outlet I_M vs Grid Resolution", fontsize=11, fontweight='bold')
ax_r.legend(fontsize=9, loc='lower right', framealpha=0.92)
ax_r.grid(True, axis='y', linestyle=':', alpha=0.4, zorder=0)

ax_r.annotate("Selected\ngrid",
              xy=(x[selected], IM_out[selected]),
              xytext=(x[selected]+0.45, IM_out[selected]+0.003),
              fontsize=9, color='#0d47a1', fontweight='bold',
              arrowprops=dict(arrowstyle='->', color='#0d47a1', lw=1.5))

fig_b.suptitle(
    "Resolution Sensitivity Check  —  Case 2 (10% H2)\n"
    "Four grid sizes tested  |  Fine grid (80 × 220) selected: L95 within 0.4% of Very Fine",
    fontsize=12, fontweight='bold', color='#1a237e', y=1.02)

plt.tight_layout(pad=1.5)
out_b = os.path.join(OUT, "Fig_Resolution_Sensitivity.png")
fig_b.savefig(out_b, dpi=260, bbox_inches='tight', facecolor='white')
print(f"Saved: {out_b}")
