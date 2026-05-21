import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

fig, axes = plt.subplots(1, 2, figsize=(16, 7),
                          gridspec_kw={'width_ratios': [2.2, 1]})
fig.patch.set_facecolor('white')

L   = 13.5
R   = 1.6
rh2 = 0.5
zc1 = 4.0
zc2 = 6.0

# ══════════════════════════════════════════════════════════
# LEFT: Side view
# ══════════════════════════════════════════════════════════
ax = axes[0]
ax.set_xlim(-1.5, 16)
ax.set_ylim(-3.8, 3.8)
ax.set_aspect('equal')
ax.axis('off')

# Pipe walls
for sign in [1, -1]:
    ax.plot([0, L], [sign*R, sign*R], color='#37474f', lw=3)
    ax.plot([0, zc1], [sign*rh2, sign*rh2], color='#37474f', lw=2)

ax.plot([zc1, zc1], [-rh2, rh2], color='#37474f', lw=2)
ax.plot([0, 0], [-R, -rh2], color='#37474f', lw=3)
ax.plot([0, 0], [rh2, R], color='#37474f', lw=3)
ax.plot([L, L], [-R, R], color='#37474f', lw=3)

# Fill regions
for sign in [1, -1]:
    ax.fill_betweenx([sign*rh2, sign*R], 0, zc1, color='#bbdefb', alpha=0.5)
ax.fill_betweenx([-rh2, rh2], 0, zc1, color='#ffcdd2', alpha=0.7)
ax.fill_betweenx([-R, R], zc1, zc2, color='#ffe0b2', alpha=0.6)
ax.fill_betweenx([-R, R], zc2, L, color='#c8e6c9', alpha=0.45)

# Cavity notches
for sign in [1, -1]:
    for zi in np.linspace(zc1+0.1, zc2-0.1, 9):
        notch_h = 0.35 * sign
        notch_y = sign*R if sign == 1 else sign*R
        rect = mpatches.FancyBboxPatch(
            (zi - 0.08, notch_y if sign==1 else notch_y + notch_h),
            0.16, abs(notch_h),
            boxstyle="square,pad=0", lw=1,
            edgecolor='#795548', facecolor='#bcaaa4', zorder=4)
        ax.add_patch(rect)

# Centreline
ax.plot([0, L], [0, 0], color='#aaa', lw=1.2, linestyle='--', zorder=1)
ax.text(0.15, 0.12, 'Centreline (axis of symmetry)', fontsize=7.5, color='#888', style='italic')

# Flow arrows
for y in [1.05, -1.05]:
    ax.annotate("", xy=(1.3, y), xytext=(0.15, y),
                arrowprops=dict(arrowstyle='->', color='#1565c0', lw=2))
ax.text(0.7, 1.38, "Natural Gas  V = 8.0 m/s", fontsize=9, color='#1565c0', fontweight='bold')

ax.annotate("", xy=(1.3, 0), xytext=(0.15, 0),
            arrowprops=dict(arrowstyle='->', color='#c62828', lw=2))
ax.text(0.7, -0.35, "Hydrogen  V = 4 to 35 m/s", fontsize=9, color='#c62828', fontweight='bold')

ax.annotate("", xy=(L+0.9, 0), xytext=(L+0.1, 0),
            arrowprops=dict(arrowstyle='->', color='#2e7d32', lw=2.5))
ax.text(L+1.05, 0.4, "H2-NG\nMixture", ha='center', fontsize=9, color='#2e7d32', fontweight='bold')

# Zone labels
ax.text(zc1/2,        -R-0.6, "Pre-mixing zone\n(400 mm)",       ha='center', fontsize=8.5, color='#1565c0', fontweight='bold')
ax.text((zc1+zc2)/2,  -R-0.6, "Cavity zone\n(200 mm)",           ha='center', fontsize=8.5, color='#e65100', fontweight='bold')
ax.text((zc2+L)/2,    -R-0.6, "Downstream mixing zone\n(750 mm)",ha='center', fontsize=8.5, color='#2e7d32', fontweight='bold')

for xb in [0, zc1, zc2, L]:
    ax.plot([xb, xb], [-R-0.25, -R-0.38], color='#555', lw=1)
ax.plot([0,   zc1], [-R-0.38, -R-0.38], color='#1565c0', lw=1.5)
ax.plot([zc1, zc2], [-R-0.38, -R-0.38], color='#e65100', lw=1.5)
ax.plot([zc2,   L], [-R-0.38, -R-0.38], color='#2e7d32', lw=1.5)

# Dimension: total length
ax.annotate("", xy=(L, -R-1.15), xytext=(0, -R-1.15),
            arrowprops=dict(arrowstyle='<->', color='black', lw=1.2))
ax.text(L/2, -R-1.42, "Total Length  L = 1350 mm", ha='center', fontsize=9.5, fontweight='bold')
ax.plot([0, 0], [-(R+0.98), -(R+1.25)], color='black', lw=1)
ax.plot([L, L], [-(R+0.98), -(R+1.25)], color='black', lw=1)

# Dimension: D1
ax.annotate("", xy=(-0.7, R), xytext=(-0.7, -R),
            arrowprops=dict(arrowstyle='<->', color='#37474f', lw=1.2))
ax.text(-1.25, 0, "D1 = 80 mm", ha='center', va='center', fontsize=8.5,
        color='#37474f', rotation=90, fontweight='bold')
ax.plot([-0.5, -0.85], [R, R],   color='#37474f', lw=1)
ax.plot([-0.5, -0.85], [-R, -R], color='#37474f', lw=1)

# Dimension: D2
ax.annotate("", xy=(-0.7, rh2), xytext=(-0.7, 0),
            arrowprops=dict(arrowstyle='<->', color='#c62828', lw=1.2))
ax.text(-1.25, rh2/2, "D2 = 25 mm", ha='center', va='center', fontsize=8,
        color='#c62828', rotation=90)

# Cavity zone width
ax.annotate("", xy=(zc2, R+0.75), xytext=(zc1, R+0.75),
            arrowprops=dict(arrowstyle='<->', color='#e65100', lw=1.2))
ax.text((zc1+zc2)/2, R+0.95, "9 ring cavities  |  120 deg helical torsion  |  200 mm",
        ha='center', fontsize=8.5, color='#e65100', fontweight='bold')
ax.plot([zc1, zc1], [R+0.42, R+0.85], color='#e65100', lw=1)
ax.plot([zc2, zc2], [R+0.42, R+0.85], color='#e65100', lw=1)

ax.set_title("(a)  Side View  —  Longitudinal Cross-Section",
             fontsize=11, fontweight='bold', pad=10)

# ══════════════════════════════════════════════════════════
# RIGHT: Front view (cross-section at cavity)
# ══════════════════════════════════════════════════════════
ax2 = axes[1]
ax2.set_xlim(-2.3, 2.3)
ax2.set_ylim(-2.6, 2.8)
ax2.set_aspect('equal')
ax2.axis('off')
ax2.set_title("(b)  Front View  —  Cross-Section at Cavity Zone",
              fontsize=11, fontweight='bold', pad=10)

# Outer pipe
outer_fill = plt.Circle((0, 0), 1.6, color='#e8f5e9', alpha=0.5)
ax2.add_patch(outer_fill)
outer = plt.Circle((0, 0), 1.6, color='#37474f', fill=False, lw=3)
ax2.add_patch(outer)

# NG annulus
annulus = mpatches.Annulus((0, 0), 1.6, 1.1, color='#bbdefb', alpha=0.6)
ax2.add_patch(annulus)

# 9 ring cavities
n_cav = 9
for i in range(n_cav):
    angle = 2 * np.pi * i / n_cav + np.pi/2
    cx = 1.6 * np.cos(angle)
    cy = 1.6 * np.sin(angle)
    cav = plt.Circle((cx, cy), 0.22, color='#bcaaa4', ec='#795548', lw=1.5, zorder=4)
    ax2.add_patch(cav)
    # swirl arrow
    tang_x = -np.sin(angle)
    tang_y =  np.cos(angle)
    ax2.annotate("", xy=(cx + 0.13*tang_x, cy + 0.13*tang_y),
                 xytext=(cx - 0.09*tang_x, cy - 0.09*tang_y),
                 arrowprops=dict(arrowstyle='->', color='#e65100', lw=1.5))

# H2 core
h2_core = plt.Circle((0, 0), 0.5, color='#ffcdd2', alpha=0.9, ec='#c62828', lw=2, zorder=3)
ax2.add_patch(h2_core)

# Labels
ax2.text(0, 0, "H2\nCore", ha='center', va='center', fontsize=10,
         color='#c62828', fontweight='bold', zorder=5)
ax2.text(0, 1.05, "Natural Gas\nAnnulus", ha='center', va='center', fontsize=9,
         color='#1565c0', fontweight='bold')

# Dimension lines
ax2.annotate("", xy=(0.5, -1.9), xytext=(0, -1.9),
             arrowprops=dict(arrowstyle='<->', color='#c62828', lw=1.2))
ax2.text(0.25, -2.1, "r = 12.5 mm", ha='center', fontsize=8, color='#c62828')

ax2.annotate("", xy=(1.6, -1.9), xytext=(0, -1.9),
             arrowprops=dict(arrowstyle='<->', color='#37474f', lw=1.2))
ax2.text(0.8, -2.28, "R = 40 mm", ha='center', fontsize=9, color='#37474f', fontweight='bold')
ax2.plot([0, 0],     [-1.75, -2.0], color='#37474f', lw=1)
ax2.plot([1.6, 1.6], [-1.75, -2.0], color='#37474f', lw=1)

ax2.text(0, 2.25, "9 Ring Cavities\n120 deg Helical Torsion",
         ha='center', fontsize=9, color='#795548', fontweight='bold',
         bbox=dict(boxstyle='round,pad=0.35', facecolor='#fff3e0', edgecolor='#795548', lw=1.2))

# ── Legend ────────────────────────────────────────────────
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#ffcdd2', edgecolor='#c62828', label='Hydrogen (H2) flow'),
    Patch(facecolor='#bbdefb', edgecolor='#1565c0', label='Natural Gas (NG) flow'),
    Patch(facecolor='#ffe0b2', edgecolor='#e65100', label='Cavity / swirl zone'),
    Patch(facecolor='#c8e6c9', edgecolor='#2e7d32', label='Mixed gas region'),
]
fig.legend(handles=legend_elements, loc='lower center', ncol=4,
           fontsize=9.5, frameon=True, framealpha=0.95,
           bbox_to_anchor=(0.5, -0.03))

fig.suptitle("Coaxial Swirl Static Mixer — Geometry Schematic\n"
             "H2 Blending into Natural Gas Pipeline  |  Based on Liu et al. (2025)",
             fontsize=13, fontweight='bold', color='#1a237e', y=1.02)

plt.tight_layout(pad=1.5)
plt.savefig("Deliverables/03_Plots/Fig_Geometry_Schematic.png",
            dpi=280, bbox_inches='tight', facecolor='white')
print("Saved Fig_Geometry_Schematic.png")
