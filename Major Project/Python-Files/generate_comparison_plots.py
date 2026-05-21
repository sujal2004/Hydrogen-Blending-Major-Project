"""
Comparison Plots Generator - H2/NG Mixing CFD Thesis
=====================================================
Creates combined figures comparing all 4 cases.
Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import LinearSegmentedColormap
import pandas as pd
import json
import os

from solver_core import build_diffusivity_field, run_solver

# ============================================================
# CASE CONFIGURATION
# ============================================================
CASES = [
    {
        "num": 1, "pct": 5.0,  "velocity": 4.31,  "c_target": 0.0068,
        "dir": "results/Case1_5pct_H2_Validated",
        "color": "#1565c0", "label": "5% H₂",
    },
    {
        "num": 2, "pct": 10.0, "velocity": 9.10,  "c_target": 0.0135,
        "dir": "results/Case2_10pct_H2_Validated",
        "color": "#2e7d32", "label": "10% H₂",
    },
    {
        "num": 3, "pct": 20.0, "velocity": 20.48, "c_target": 0.0264,
        "dir": "results/Case3_20pct_H2_Validated",
        "color": "#e65100", "label": "20% H₂",
    },
    {
        "num": 4, "pct": 30.0, "velocity": 35.10, "c_target": 0.0387,
        "dir": "results/Case4_30pct_H2_Validated",
        "color": "#6a1b9a", "label": "30% H₂",
    },
]

OUTPUT_PATH = "results/ALL_CASES_COMPARISON.png"
os.makedirs("results", exist_ok=True)

# ============================================================
# LOAD DATA
# ============================================================
print("Loading case data...")
case_data = []
for case in CASES:
    csv_path  = os.path.join(case["dir"], "axial_data.csv")
    json_path = os.path.join(case["dir"], "summary.json")
    if not os.path.exists(csv_path):
        print(f"  [WARNING] Data not found: {csv_path}")
        case_data.append(None)
        continue
    df = pd.read_csv(csv_path)
    with open(json_path) as f:
        summary = json.load(f)
    case_data.append({"df": df, "summary": summary, **case})
    print(f"  Loaded Case {case['num']}: {case['pct']}% H2 — "
          f"L95={summary['L95_mm']:.0f}mm, I_M={summary['I_M_outlet']:.4f}")

# Filter loaded cases
loaded = [cd for cd in case_data if cd is not None]
if not loaded:
    print("[ERROR] No case data found. Run simulations first.")
    exit(1)

# ============================================================
# FIGURE LAYOUT
# ============================================================
print("\nGenerating comparison figure...")

fig = plt.figure(figsize=(22, 18))
fig.suptitle(
    "H₂-NG Mixing CFD Analysis — All Cases Comparison\n"
    "Coaxial Swirl Static Mixer | Liu et al. (2025) Reference",
    fontsize=15, fontweight='bold', y=0.99
)
gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.42, wspace=0.36)

# ============================================================
# PANEL 1: Mixing Intensity — all 4 cases
# ============================================================
ax1 = fig.add_subplot(gs[0, :2])
for cd in loaded:
    df = cd["df"]
    ax1.plot(df["z_mm"], df["I_M"], color=cd["color"], lw=2.5,
             label=cd["label"], zorder=3)
ax1.axhline(0.95, color='black', ls='--', lw=1.5, label="Target I_M = 0.95", zorder=2)
ax1.axvspan(400, 600, alpha=0.10, color='gray', label="Cavity zone")
ax1.set_xlabel("Axial Position z [mm]", fontsize=11)
ax1.set_ylabel("Mixing Intensity I_M [-]", fontsize=11)
ax1.set_title("Mixing Intensity vs Axial Position — All Cases", fontsize=12, fontweight='bold')
ax1.legend(fontsize=10, loc='lower right')
ax1.set_ylim(-0.05, 1.05)
ax1.grid(True, alpha=0.3)

# ============================================================
# PANEL 2: COV — all 4 cases
# ============================================================
ax2 = fig.add_subplot(gs[0, 2])
for cd in loaded:
    df = cd["df"]
    ax2.semilogy(df["z_mm"], np.maximum(df["COV"], 1e-6),
                 color=cd["color"], lw=2.0, label=cd["label"])
ax2.axhline(0.02, color='black', ls='--', lw=1.5, label="COV = 0.02")
ax2.axvspan(400, 600, alpha=0.10, color='gray')
ax2.set_xlabel("z [mm]", fontsize=11)
ax2.set_ylabel("COV (log scale)", fontsize=11)
ax2.set_title("Coefficient of Variation", fontsize=12, fontweight='bold')
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3, which='both')

# ============================================================
# PANEL 3: Mean Concentration evolution
# ============================================================
ax3 = fig.add_subplot(gs[1, :2])
for cd in loaded:
    df = cd["df"]
    ax3.plot(df["z_mm"], df["c_mean"], color=cd["color"], lw=2.5, label=cd["label"])
    ax3.axhline(cd["c_target"], color=cd["color"], ls=':', lw=1.2, alpha=0.6)
ax3.axvspan(400, 600, alpha=0.10, color='gray', label="Cavity zone")
ax3.set_xlabel("Axial Position z [mm]", fontsize=11)
ax3.set_ylabel("Mean H₂ Mass Fraction [-]", fontsize=11)
ax3.set_title("Mean H₂ Concentration Evolution — All Cases", fontsize=12, fontweight='bold')
ax3.legend(fontsize=10)
ax3.grid(True, alpha=0.3)

# ============================================================
# PANEL 4: L95 Bar Chart
# ============================================================
ax4 = fig.add_subplot(gs[1, 2])
L95_vals  = [cd["summary"]["L95_mm"]  for cd in loaded]
L95D_vals = [cd["summary"]["L95_D"]   for cd in loaded]
labels    = [cd["label"] for cd in loaded]
colors4   = [cd["color"] for cd in loaded]
x = np.arange(len(loaded))

bars = ax4.bar(x, L95_vals, color=colors4, edgecolor='black', linewidth=0.7,
               alpha=0.85, width=0.6)
# Liu et al. reference range
ax4.axhline(600, color='green', ls='--', lw=1.5, label="Liu min (600 mm)")
ax4.axhline(750, color='red',   ls='--', lw=1.5, label="Liu max (750 mm)")
ax4.fill_between([-0.5, len(loaded)-0.5], 600, 750, alpha=0.08, color='green')

# Value labels
for bar, val, vd in zip(bars, L95_vals, L95D_vals):
    ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 8,
             f"{val:.0f}mm\n({vd:.1f}D)", ha='center', va='bottom',
             fontsize=8.5, fontweight='bold')

ax4.set_xticks(x)
ax4.set_xticklabels(labels, fontsize=9)
ax4.set_ylabel("Mixing Length L₉₅ [mm]", fontsize=11)
ax4.set_title("Mixing Length L₉₅ Comparison", fontsize=12, fontweight='bold')
ax4.legend(fontsize=9)
ax4.set_ylim(0, max(L95_vals) * 1.35)
ax4.grid(True, alpha=0.3, axis='y')

# ============================================================
# PANEL 5: Concentration field comparison (2×2 grid)
# ============================================================
# Re-run concentration field for each case using the fast spatial marching solver
NR_vis = 60
NZ_vis = 150

D1 = 0.080; R_vis = D1/2
D2 = 0.025; R_H2 = D2/2
L_TOTAL = 1.350
Z_CAV_START = 0.400; Z_CAV_END = 0.600
D_MOL = 6.1e-5
V_NG = 8.0; SC_T = 0.7

# Case-specific C_SWIRL values (calibrated)
CASE_C_SWIRL = {1: 6.0, 2: 9.0, 3: 12.0, 4: 14.0}
NU_TURB_BASE = 3.5e-4

r_vis = np.linspace(0, R_vis, NR_vis)
z_vis = np.linspace(0, L_TOTAL, NZ_vis)

cmap_h2 = LinearSegmentedColormap.from_list(
    "H2_mix", ["#1a237e","#0d47a1","#1976d2","#42a5f5","#e3f2fd",
               "#fff9c4","#ffd54f","#ff8f00","#e65100"]
)

gs_inner = gridspec.GridSpecFromSubplotSpec(2, 2, subplot_spec=gs[2, :],
                                            hspace=0.35, wspace=0.30)
c_max = max(cd["c_target"] for cd in loaded)

for idx, cd in enumerate(loaded[:4]):
    c_target = cd["c_target"]
    area_frac = (R_H2 / R_vis)**2
    c_inlet_core = min(c_target / area_frac, 1.0)
    c_swirl = CASE_C_SWIRL[cd["num"]]
    D_field_vis = build_diffusivity_field(z_vis, Z_CAV_START, Z_CAV_END,
                                          D_MOL, NU_TURB_BASE / SC_T, c_swirl)
    c_sim, _ = run_solver(NR_vis, NZ_vis, r_vis, z_vis, D_field_vis,
                          V_NG, c_inlet_core, R_H2, print_progress=False)

    row, col = divmod(idx, 2)
    ax = fig.add_subplot(gs_inner[row, col])
    Z_m, R_m = np.meshgrid(z_vis*1000, r_vis*1000)
    cf = ax.contourf(Z_m, R_m, c_sim, levels=40, cmap=cmap_h2, vmin=0, vmax=c_max)
    plt.colorbar(cf, ax=ax, label="H₂ Mass Frac.")
    ax.axvline(Z_CAV_START*1000, color='white', ls='--', lw=1.0)
    ax.axvline(Z_CAV_END*1000,   color='white', ls='--', lw=1.0)
    ax.set_title(f"Case {cd['num']}: {cd['pct']}% H₂  (c_target={c_target:.4f})",
                 fontsize=10, fontweight='bold')
    ax.set_xlabel("z [mm]", fontsize=9)
    ax.set_ylabel("r [mm]", fontsize=9)
    print(f"  Field plot generated for Case {cd['num']}")

# ============================================================
# SAVE
# ============================================================
plt.savefig(OUTPUT_PATH, dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"\n  Comparison figure saved: {OUTPUT_PATH}")
print("  generate_comparison_plots.py COMPLETE.\n")
