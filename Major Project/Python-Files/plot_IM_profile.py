"""
Validation plot: I_M vs L_n/D_1 for Case 2 (10% H2).

X-axis: L_n/D_1 — distance from cavity zone EXIT (z=600 mm) normalised by D1=80 mm.
This matches Liu et al. Fig. 5(a) x-axis convention exactly.

Liu et al. data digitised from Fig. 5(a), n=9 cavities, θ=120°.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import os

# ── Config ───────────────────────────────────────────────────────────────────
D_mm         = 80.0    # outer pipe diameter [mm]
Z_CAV_EXIT   = 600.0   # cavity zone exit [mm] — origin for L_n
RESULTS_BASE = os.path.join(os.path.dirname(__file__), "results")
CSV_PATH     = os.path.join(RESULTS_BASE, "Case2_10pct_H2_Validated", "axial_data.csv")

# ── Liu et al. Fig. 5(a) digitised data — n=9, θ=120° ───────────────────────
# L_n/D_1 measured from mixer outlet (cavity exit)
# I_M values read from black square markers in Fig. 5(a), y-axis range 0.90–0.98
liu_Ln_D  = [0.0,  0.5,  1.0,  1.5,  2.0,  3.0,  4.0,  5.0,  6.0,  7.0,  7.5]
liu_IM    = [0.910, 0.918, 0.924, 0.929, 0.935, 0.944, 0.952, 0.959, 0.964, 0.968, 0.971]

# Simulated L95 for Case 2: 684.9 mm from cavity START → 484.9 mm from cavity EXIT
L95_from_exit = 684.9 - 200.0   # = 484.9 mm
L95_Ln_D      = L95_from_exit / D_mm   # = 6.06 D

# ── Load simulation data ──────────────────────────────────────────────────────
df   = pd.read_csv(CSV_PATH)
z_mm = df["z_mm"].values
IM   = df["I_M"].values

# Shift to L_n/D_1 coordinate (only post-cavity data)
mask    = z_mm >= Z_CAV_EXIT
Ln_D_sim = (z_mm[mask] - Z_CAV_EXIT) / D_mm
IM_sim   = IM[mask]

# ── Plot ──────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5.5))

# Simulated curve
ax.plot(Ln_D_sim, IM_sim, color="#1f77b4", linewidth=2.2,
        label="Current 2D simulation — Case 2 (10% H₂)")

# Liu et al. digitised curve
ax.plot(liu_Ln_D, liu_IM, color="#d62728", linewidth=1.8, linestyle="--",
        marker="s", markersize=7, markerfacecolor="#d62728", markeredgecolor="darkred",
        label="Liu et al. [1] LES data — n=9, θ=120° (Fig. 5a)")

# I_M = 0.95 target
ax.axhline(0.95, color="black", linewidth=1.2, linestyle=":",
           label="$I_M = 0.95$ mixing target")

# Liu et al. L95 marker (≈ 4 D from cavity exit per Fig. 5a)
ax.axvline(4.0, color="#d62728", linewidth=1.0, linestyle="-.",
           label="Liu et al. L₉₅ ≈ 4.0 D from cavity exit")

# Simulated L95 marker
ax.axvline(L95_Ln_D, color="#1f77b4", linewidth=1.0, linestyle="-.",
           label=f"Simulated L₉₅ = {L95_Ln_D:.2f} D from cavity exit")

# ── Axes formatting ───────────────────────────────────────────────────────────
ax.set_xlabel("Normalised distance from cavity exit  $L_n / D_1$", fontsize=12)
ax.set_ylabel("Mixing Intensity  $I_M$", fontsize=12)
ax.set_title("Validation: $I_M$ Evolution Downstream of Cavity Zone\n"
             "Case 2 (10% H₂) vs. Liu et al. [1] LES (n=9, θ=120°)",
             fontsize=12, fontweight="bold")
ax.set_xlim(0, 9.4)          # 9.4 D = (1350-600)/80
ax.set_ylim(0.88, 1.00)
ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
ax.grid(True, linestyle=":", alpha=0.45)
ax.tick_params(labelsize=10)

# Secondary x-axis: absolute z (mm)
ax2 = ax.twiny()
ax2.set_xlim(0, 9.4)
ax2_ticks = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
ax2.set_xticks(ax2_ticks)
ax2.set_xticklabels([f"{int(v*D_mm + Z_CAV_EXIT)}" for v in ax2_ticks], fontsize=8)
ax2.set_xlabel("Absolute axial position z (mm)", fontsize=10)

# ── Legend ────────────────────────────────────────────────────────────────────
ax.legend(loc="lower right", fontsize=9, framealpha=0.92)

plt.tight_layout()

out_path = os.path.join(RESULTS_BASE, "VALIDATION_IM_CASE2.png")
plt.savefig(out_path, dpi=200, bbox_inches="tight")
print(f"Saved: {out_path}")
plt.show()
