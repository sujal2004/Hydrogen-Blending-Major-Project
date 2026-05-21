"""
Summary Table Generator - H2/NG Mixing CFD Thesis
==================================================
Reads all 4 summary.json files and creates a formatted summary table.
Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817
"""

import json
import os
import pandas as pd

CASE_DIRS = [
    "results/Case1_5pct_H2_Validated",
    "results/Case2_10pct_H2_Validated",
    "results/Case3_20pct_H2_Validated",
    "results/Case4_30pct_H2_Validated",
]

# Liu et al. (2025) reference values
LIU_REF = {
    1: {"L95_mm": 600, "L95_D": 7.5, "I_M_outlet": 0.97, "COV_outlet": 0.015, "delta_P_Pa": 37},
    2: {"L95_mm": 650, "L95_D": 8.1, "I_M_outlet": 0.97, "COV_outlet": 0.015, "delta_P_Pa": 37},
    3: {"L95_mm": 700, "L95_D": 8.8, "I_M_outlet": 0.97, "COV_outlet": 0.015, "delta_P_Pa": 37},
    4: {"L95_mm": 750, "L95_D": 9.4, "I_M_outlet": 0.97, "COV_outlet": 0.015, "delta_P_Pa": 37},
}

os.makedirs("results", exist_ok=True)

print("=" * 90)
print("  BTech CFD Thesis — H2/NG Mixing Summary Table")
print("  Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817")
print("=" * 90)

rows = []
for case_dir in CASE_DIRS:
    json_path = os.path.join(case_dir, "summary.json")
    if not os.path.exists(json_path):
        print(f"  [WARNING] Not found: {json_path}")
        continue
    with open(json_path) as f:
        s = json.load(f)

    ref = LIU_REF.get(s["case"], {})
    row = {
        "Case": s["case"],
        "H2_Vol%": s["H2_vol_pct"],
        "H2_Vel_ms": s["H2_velocity_ms"],
        "c_target": s["c_target"],
        "c_outlet_sim": round(s["c_outlet"], 5),
        "c_error_pct": round(s["c_error_pct"], 2),
        "I_M_outlet_sim": round(s["I_M_outlet"], 4),
        "I_M_outlet_ref": ref.get("I_M_outlet", "N/A"),
        "COV_outlet_sim": round(s["COV_outlet"], 5),
        "COV_outlet_ref": ref.get("COV_outlet", "N/A"),
        "L95_mm_sim": round(s["L95_mm"], 1),
        "L95_mm_ref": ref.get("L95_mm", "N/A"),
        "L95_D_sim": round(s["L95_D"], 2),
        "L95_D_ref": ref.get("L95_D", "N/A"),
        "delta_P_Pa": s["delta_P_Pa"],
        "Validated": "YES" if s["validation_pass"] else "NO",
        "Runtime_s": round(s["runtime_s"], 1),
    }
    rows.append(row)

if not rows:
    print("[ERROR] No summary data found. Run simulations first.")
    exit(1)

df = pd.DataFrame(rows)

# Save CSV
csv_path = "results/SUMMARY_TABLE.csv"
df.to_csv(csv_path, index=False)
print(f"\n  Table saved: {csv_path}")

# Print formatted table
print(f"\n{'-'*90}")
print(f"  {'Case':<6} {'H2%':<6} {'c_target':<10} {'c_sim':<10} {'Err%':<7} "
      f"{'I_M_sim':<10} {'COV_sim':<10} {'L95(mm)':<10} {'L95/D':<8} {'Valid':<7}")
print(f"{'-'*90}")
for _, row in df.iterrows():
    print(f"  {int(row.Case):<6} {row['H2_Vol%']:<6.0f} "
          f"{row.c_target:<10.4f} {row.c_outlet_sim:<10.5f} "
          f"{row.c_error_pct:<7.2f} {row.I_M_outlet_sim:<10.4f} "
          f"{row.COV_outlet_sim:<10.5f} {row.L95_mm_sim:<10.1f} "
          f"{row.L95_D_sim:<8.2f} {row.Validated:<7}")

print(f"{'-'*90}")
print(f"\n  === COMPARISON WITH LIU ET AL. (2025) ===")
print(f"\n  {'Case':<6} {'Metric':<20} {'Simulation':<15} {'Liu et al.':<15} {'Diff%':<10}")
print(f"  {'-'*65}")
for _, row in df.iterrows():
    case = int(row.Case)
    ref = LIU_REF.get(case, {})
    for metric, sim_key, ref_key in [
        ("L95 [mm]",    "L95_mm_sim",     "L95_mm"),
        ("L95/D [-]",   "L95_D_sim",      "L95_D"),
        ("I_M outlet",  "I_M_outlet_sim", "I_M_outlet"),
        ("COV outlet",  "COV_outlet_sim", "COV_outlet"),
    ]:
        sim_val = row[sim_key]
        ref_val = ref.get(ref_key, None)
        if ref_val:
            diff = abs(sim_val - ref_val) / ref_val * 100
            print(f"  {case:<6} {metric:<20} {sim_val:<15.4f} {ref_val:<15.4f} {diff:<10.1f}%")
    print(f"  {'-'*65}")

print(f"\n  generate_summary_table.py COMPLETE.\n")
