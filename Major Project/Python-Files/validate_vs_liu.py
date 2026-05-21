"""
Validation vs Liu et al. (2025) - H2/NG Mixing CFD Thesis
==========================================================
Compares simulation results with experimental data ranges from Liu et al.
Creates validation plot with error bars.
Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import json
import os

os.makedirs("results", exist_ok=True)

# ============================================================
# SIMULATION RESULTS (loaded from summary.json)
# ============================================================
CASE_DIRS = [
    "results/Case1_5pct_H2_Validated",
    "results/Case2_10pct_H2_Validated",
    "results/Case3_20pct_H2_Validated",
    "results/Case4_30pct_H2_Validated",
]

# ============================================================
# LIU ET AL. (2025) REFERENCE DATA
# (central values ± uncertainty estimated from paper figures)
# ============================================================
LIU = {
    "H2_pct":    [5, 10, 20, 30],
    "L95_mm":    [600, 650, 700, 750],
    "L95_err":   [30,  35,  40,  50],    # estimated ±uncertainty [mm]
    "L95_D":     [7.5, 8.1, 8.8, 9.4],
    "L95_D_err": [0.4, 0.4, 0.5, 0.6],
    "I_M":       [0.970, 0.970, 0.965, 0.960],
    "I_M_err":   [0.015, 0.015, 0.020, 0.020],
    "COV":       [0.015, 0.015, 0.018, 0.020],
    "COV_err":   [0.005, 0.005, 0.005, 0.005],
    "dP":        [37.0, 37.0, 37.0, 37.0],
    "dP_err":    [2.0,  2.0,  2.0,  2.0],
}

# ============================================================
# LOAD SIMULATION DATA
# ============================================================
sim_data = []
for case_dir in CASE_DIRS:
    json_path = os.path.join(case_dir, "summary.json")
    if not os.path.exists(json_path):
        print(f"  [WARNING] Not found: {json_path}")
        sim_data.append(None)
        continue
    with open(json_path) as f:
        sim_data.append(json.load(f))
    s = sim_data[-1]
    print(f"  Loaded Case {s['case']}: {s['H2_vol_pct']}% H2")

sim_loaded = [s for s in sim_data if s is not None]
if not sim_loaded:
    print("[ERROR] No simulation data found. Run simulations first.")
    exit(1)

# ============================================================
# EXTRACT SIMULATION VALUES
# ============================================================
SIM = {
    "H2_pct":  [s["H2_vol_pct"]    for s in sim_loaded],
    "L95_mm":  [s["L95_mm"]        for s in sim_loaded],
    "L95_D":   [s["L95_D"]         for s in sim_loaded],
    "I_M":     [s["I_M_outlet"]    for s in sim_loaded],
    "COV":     [s["COV_outlet"]    for s in sim_loaded],
    "dP":      [s["delta_P_Pa"]    for s in sim_loaded],
}

# ============================================================
# VALIDATION FIGURE (2×3 panels)
# ============================================================
print("\nGenerating validation figure...")

fig = plt.figure(figsize=(18, 12))
fig.suptitle(
    "Validation vs Liu et al. (2025) — H₂/NG Mixing in Coaxial Swirl Static Mixer\n"
    "BTech CFD Thesis Simulation Results vs Experimental Reference",
    fontsize=14, fontweight='bold', y=0.99
)
gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.42, wspace=0.38)

X = np.array(SIM["H2_pct"])
X_ref = np.array(LIU["H2_pct"])

PANELS = [
    ("L95_mm",  "Mixing Length L₉₅ [mm]",     "L₉₅ vs H₂ Concentration",      [550, 800]),
    ("L95_D",   "Normalized Mixing Length L₉₅/D", "L₉₅/D vs H₂ Concentration", [6, 11]),
    ("I_M",     "Mixing Intensity I_M [-]",    "I_M at Outlet",                 [0.90, 1.02]),
    ("COV",     "Coefficient of Variation [-]","COV at Outlet",                 [0, 0.06]),
    ("dP",      "Pressure Drop ΔP [Pa]",       "Pressure Drop",                 [20, 60]),
]

for idx, (key, ylabel, title, ylim) in enumerate(PANELS):
    row, col = divmod(idx, 3)
    ax = fig.add_subplot(gs[row, col])

    # Liu reference (with error bars)
    err_key = key + "_err" if key + "_err" in LIU else None
    y_ref = np.array(LIU[key])
    y_err = np.array(LIU.get(key + "_err", [0]*len(y_ref)))

    ax.errorbar(X_ref, y_ref, yerr=y_err, fmt='s--',
                color='#c62828', capsize=5, capthick=1.5, elinewidth=1.5,
                markersize=8, linewidth=1.8, label="Liu et al. (2025)", zorder=3)

    # Simulation results
    y_sim = np.array(SIM[key])
    ax.plot(X, y_sim, 'o-', color='#1565c0',
            markersize=9, linewidth=2.0, markeredgecolor='white',
            markeredgewidth=1.5, label="Simulation (this work)", zorder=4)

    # Annotate points
    for xi, yi in zip(X, y_sim):
        ax.annotate(f"{yi:.3g}", (xi, yi),
                    textcoords="offset points", xytext=(5, 6),
                    fontsize=8, color='#1565c0')

    # Validation band
    if ylim:
        ax.set_ylim(ylim)

    ax.set_xlabel("H₂ Volume Fraction [%]", fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_title(title, fontsize=11, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_xticks([5, 10, 20, 30])

# Panel 6: Percentage difference table
ax6 = fig.add_subplot(gs[1, 2])
ax6.axis('off')

table_data = []
headers = ["Case", "Metric", "Sim", "Liu", "Diff%"]
for s in sim_loaded:
    case = s["case"]
    idx = case - 1
    for metric, sim_val, ref_val in [
        ("L95 [mm]",   s["L95_mm"],       LIU["L95_mm"][idx]),
        ("I_M",        s["I_M_outlet"],   LIU["I_M"][idx]),
        ("COV",        s["COV_outlet"],   LIU["COV"][idx]),
    ]:
        diff = abs(sim_val - ref_val) / ref_val * 100
        table_data.append([f"C{case}", metric, f"{sim_val:.4g}",
                            f"{ref_val:.4g}", f"{diff:.1f}%"])

col_labels = ["Case", "Metric", "Simulation", "Liu et al.", "Error%"]
tbl = ax6.table(cellText=table_data, colLabels=col_labels,
                loc='center', cellLoc='center')
tbl.auto_set_font_size(False)
tbl.set_fontsize(8)
tbl.scale(1.0, 1.35)

# Color header row
for j in range(len(col_labels)):
    tbl[(0, j)].set_facecolor('#1565c0')
    tbl[(0, j)].set_text_props(color='white', fontweight='bold')

# Color error cells
for i, row in enumerate(table_data, 1):
    diff_val = float(row[4].replace('%', ''))
    fc = '#c8e6c9' if diff_val < 10 else ('#fff9c4' if diff_val < 20 else '#ffcdd2')
    tbl[(i, 4)].set_facecolor(fc)

ax6.set_title("Validation Summary Table", fontsize=11, fontweight='bold', pad=15)

# ============================================================
# SAVE
# ============================================================
out_path = "results/VALIDATION_COMPARISON.png"
plt.savefig(out_path, dpi=300, bbox_inches='tight', facecolor='white')
plt.close()
print(f"  Validation figure saved: {out_path}")

# ============================================================
# PRINT VALIDATION SUMMARY
# ============================================================
print(f"\n{'='*70}")
print("  VALIDATION SUMMARY")
print(f"{'='*70}")
all_ok = True
for s in sim_loaded:
    case = s["case"]
    idx = case - 1
    print(f"\n  Case {case}: {s['H2_vol_pct']}% H2")
    for metric, sim_val, ref_val, threshold_pct in [
        ("L95 [mm]",  s["L95_mm"],     LIU["L95_mm"][idx],  20.0),
        ("I_M outlet",s["I_M_outlet"], LIU["I_M"][idx],     5.0),
        ("COV outlet",s["COV_outlet"], LIU["COV"][idx],      50.0),
    ]:
        diff = abs(sim_val - ref_val) / ref_val * 100
        ok = diff < threshold_pct
        status = "PASS" if ok else "FAIL"
        if not ok: all_ok = False
        print(f"    [{status}] {metric}: Sim={sim_val:.4g}, Ref={ref_val:.4g}, Diff={diff:.1f}%")

print(f"\n{'='*70}")
print(f"  Overall validation: {'PASSED' if all_ok else 'REVIEW REQUIRED'}")
print(f"{'='*70}")
print("\n  validate_vs_liu.py COMPLETE.\n")
