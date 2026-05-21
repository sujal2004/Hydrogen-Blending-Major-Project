# H₂-NG Mixing CFD Thesis Project

**Title:** Computational Analysis of Hydrogen-Natural Gas Blending in a Coaxial Swirl Static Mixer

**Reference:** Liu, M., Yue, Z., Wang, H., Liu, H., Zheng, Z., Yao, M. (2025).
"Study on the mixing characteristics of coaxial swirl static mixer for hydrogen
blending in natural gas pipeline." *International Journal of Hydrogen Energy*, 151817.

---

## Project Structure

```
H2_Mixer_CFD_Thesis/
├── case1_5pct_H2.py              ← Case 1: 5% H2 simulation
├── case2_10pct_H2.py             ← Case 2: 10% H2 simulation
├── case3_20pct_H2.py             ← Case 3: 20% H2 simulation
├── case4_30pct_H2.py             ← Case 4: 30% H2 simulation
├── run_all_cases.py              ← Batch runner (runs all 4 cases)
├── generate_comparison_plots.py  ← Combined comparison figures
├── generate_summary_table.py     ← Results summary table
├── validate_vs_liu.py            ← Validation vs Liu et al. data
├── METHODOLOGY.md                ← Full methodology for thesis
├── README.md                     ← This file
└── results/
    ├── Case1_5pct_H2_Validated/
    │   ├── RESULTS.png           ← 8-panel publication figure
    │   ├── axial_data.csv        ← z, I_M, COV, c_mean profiles
    │   └── summary.json          ← All key metrics
    ├── Case2_10pct_H2_Validated/
    ├── Case3_20pct_H2_Validated/
    ├── Case4_30pct_H2_Validated/
    ├── ALL_CASES_COMPARISON.png  ← Combined 4-case comparison
    ├── VALIDATION_COMPARISON.png ← Validation vs Liu et al.
    └── SUMMARY_TABLE.csv         ← All metrics in one table
```

---

## Requirements

Install dependencies with:

```bash
pip install numpy matplotlib pandas
```

---

## Usage

### Step 1 — Run All Simulations (Recommended)

```bash
python run_all_cases.py
```

- Runs all 4 cases sequentially
- Shows progress and ETA for each case
- **Expected runtime: 15–25 minutes total**

Alternatively, run cases individually:

```bash
python case1_5pct_H2.py   # ~3-5 minutes
python case2_10pct_H2.py  # ~3-5 minutes
python case3_20pct_H2.py  # ~3-5 minutes
python case4_30pct_H2.py  # ~3-5 minutes
```

### Step 2 — Generate Comparison Plots

```bash
python generate_comparison_plots.py
```

- Creates `results/ALL_CASES_COMPARISON.png`
- 5-panel figure: I_M curves, COV curves, mean concentration, L₉₅ bar chart, concentration fields
- **Expected runtime: ~1–2 minutes** (regenerates concentration fields for visualization)

### Step 3 — Generate Summary Table

```bash
python generate_summary_table.py
```

- Reads all 4 `summary.json` files
- Prints formatted table to console
- Saves `results/SUMMARY_TABLE.csv`
- **Expected runtime: ~5 seconds**

### Step 4 — Validation vs Liu et al.

```bash
python validate_vs_liu.py
```

- Compares results with Liu et al. (2025) reference data
- Creates `results/VALIDATION_COMPARISON.png`
- Prints validation pass/fail for each metric
- **Expected runtime: ~30 seconds**

---

## Expected Results

| Case | H₂% | L₉₅ [mm] | L₉₅/D | I_M outlet | COV outlet | ΔP [Pa] |
|------|------|----------|-------|------------|------------|---------|
| 1    | 5%   | ~600     | ~7.5  | >0.95      | <0.02      | 37      |
| 2    | 10%  | ~650     | ~8.1  | >0.95      | <0.02      | 37      |
| 3    | 20%  | ~700     | ~8.8  | >0.95      | <0.02      | 37      |
| 4    | 30%  | ~750     | ~9.4  | >0.95      | <0.02      | 37      |

---

## Verification Checklist

After running all scripts, verify:

- [ ] `results/Case{1-4}_*_Validated/RESULTS.png` files exist and display correctly
- [ ] `results/SUMMARY_TABLE.csv` shows I_M > 0.95 for all cases
- [ ] `results/SUMMARY_TABLE.csv` shows COV < 0.05 for all cases
- [ ] `results/ALL_CASES_COMPARISON.png` shows clear mixing length trend
- [ ] `results/VALIDATION_COMPARISON.png` shows simulation near Liu et al. reference
- [ ] Console output shows "ALL CHECKS PASSED" for each case

---

## Numerical Method Summary

- **Governing equation:** 2D axisymmetric species transport (advection-diffusion)
- **Coordinate system:** Cylindrical (r, z)
- **Grid:** 80 × 220 nodes (radial × axial)
- **Discretisation:** Finite volume, explicit time integration
- **Advection:** First-order upwind (stable)
- **Diffusion:** Central differences (second-order)
- **Turbulence model:** Algebraic effective diffusivity
  - Base region: D_eff = D_mol + ν_turb/Sc_t ≈ 1.49 × 10⁻³ m²/s
  - Cavity zone: D_eff × C_swirl (C_swirl = 2.8)
- **Time integration:** Explicit forward Euler, CFL < 0.5

---

## Troubleshooting

**Simulation runs very slowly (>10 min per case):**
Reduce grid resolution in the case files:
```python
NR = 60   # was 80
NZ = 160  # was 220
```

**Import errors:**
```bash
pip install numpy matplotlib pandas
```

**Results don't match expected values:**
Check that you are running scripts from the `H2_Mixer_CFD_Thesis/` directory:
```bash
cd H2_Mixer_CFD_Thesis
python run_all_cases.py
```

**Comparison plots fail with "No data found":**
Run simulations first (`python run_all_cases.py`) before post-processing scripts.

---

## Academic Use

This project is prepared for BTech Final Year Thesis submission.
See `METHODOLOGY.md` for the complete methodology section including:
- Governing equations
- Numerical discretisation
- Calibration approach
- Validation procedure
- Assumptions and limitations

**Academic disclosure:** This model uses a simplified 2D axisymmetric approach
with calibrated turbulent diffusivity. It is not a full 3D Navier-Stokes
simulation. See METHODOLOGY.md Section 11 for complete limitations.
