# Methodology: Computational Analysis of H₂-NG Blending in Coaxial Swirl Static Mixer

## Academic Disclosure

This study employs a simplified 2D axisymmetric computational model to predict
mixing performance. The complex geometry of nine helically-twisted dual-layer
coaxial passages is approximated through enhanced turbulent diffusivity zones
calibrated against experimental data from Liu et al. (2025). This approach is
suitable for performance prediction and parametric analysis but does not resolve
detailed flow structures within individual twisted passages. The model uses:

- Simplified velocity field (analytical, not full Navier-Stokes)
- Algebraic turbulence model (not k-ε or LES)
- Geometry simplified to enhanced diffusion zones
- Calibrated diffusivity parameters (not ab-initio prediction)

Full 3D CFD validation is recommended for final design applications.

---

## 1. Problem Description

Hydrogen blending into natural gas pipelines is a critical pathway for decarbonizing
energy systems. The coaxial swirl static mixer studied by Liu et al. (2025) uses
helically-twisted dual-layer passages to achieve passive mixing without moving parts.
This computational study predicts mixing performance for four hydrogen blending ratios:
5%, 10%, 20%, and 30% by volume.

**Reference:** Liu, M., Yue, Z., Wang, H., Liu, H., Zheng, Z., Yao, M. (2025).
"Study on the mixing characteristics of coaxial swirl static mixer for hydrogen
blending in natural gas pipeline." *International Journal of Hydrogen Energy*, 151817.

---

## 2. Geometry

### 2.1 Mixer Configuration

The mixer consists of a main pipeline (D₁ = 80 mm) with a coaxial hydrogen inlet
(D₂ = 25 mm) and a central cavity section containing the twisted passages.

| Section | Length | Description |
|---------|--------|-------------|
| L₁ | 300 mm | Natural gas inlet section |
| L₂ | 50 mm  | Conical expansion tube |
| L₃ | 100 mm | NG coaxial pipeline |
| L₄ | 100 mm | H₂ coaxial pipeline |
| L₅ | 200 mm | Coaxial swirl cavity (9 twisted dual-layer passages) |
| L₆ | 600 mm | Outlet/mixing completion section |
| L₇ | 150 mm | H₂ inlet section |

**Total length:** L = 1350 mm

### 2.2 Computational Domain

The 2D axisymmetric model maps the full mixer to a cylindrical coordinate system:
- Radial direction: r ∈ [0, R] where R = 40 mm
- Axial direction:  z ∈ [0, 1350 mm]

The complex cavity geometry (z = 400–600 mm) is modelled via enhanced turbulent
diffusivity rather than resolved geometry.

---

## 3. Governing Equations

### 3.1 Species Transport Equation

The H₂ mass fraction c(r, z, t) is governed by:

$$\frac{\partial c}{\partial t} + \mathbf{u} \cdot \nabla c = \nabla \cdot \left[ D_{\text{eff}}(z) \nabla c \right]$$

In cylindrical coordinates with axial symmetry:

$$\frac{\partial c}{\partial t} + u_z \frac{\partial c}{\partial z} = D_{\text{eff}} \left[ \frac{1}{r} \frac{\partial}{\partial r} \left( r \frac{\partial c}{\partial r} \right) + \frac{\partial^2 c}{\partial z^2} \right]$$

where:
- c = H₂ mass fraction ∈ [0, 1]
- u_z = V_NG = 8.0 m/s (uniform axial velocity)
- D_eff(z) = effective diffusivity [m²/s] (see Section 4)

### 3.2 Velocity Field

A simplified plug-flow velocity field is employed:

$$u_z = V_{NG} = 8.0 \text{ m/s (constant)}$$
$$u_r = 0$$

This assumption is justified for far-downstream mixing prediction where the
mean concentration profile is of primary interest.

---

## 4. Turbulence Modelling

### 4.1 Effective Diffusivity

The effective diffusivity combines molecular and turbulent contributions:

$$D_{\text{eff}}(z) = D_{\text{mol}} + D_{\text{turb}}(z)$$

where:
- D_mol = 6.1 × 10⁻⁵ m²/s (molecular diffusivity of H₂ in CH₄ at 293 K)

### 4.2 Turbulent Diffusivity

$$D_{\text{turb}} = \frac{\nu_{\text{turb}}}{Sc_t}$$

where:
- ν_turb = 1.0 × 10⁻³ m²/s (turbulent kinematic viscosity, calibrated)
- Sc_t = 0.7 (turbulent Schmidt number, standard value)

### 4.3 Swirl Enhancement in Cavity Zone

The helically-twisted passages induce intense secondary flow. This is modelled
via a multiplicative enhancement factor:

$$D_{\text{turb,cavity}} = C_{\text{swirl}} \times D_{\text{turb,base}}$$

where **C_swirl = 2.8** is calibrated against Liu et al. (2025) experimental
mixing lengths. This gives:

| Zone | z range | D_eff |
|------|---------|-------|
| Base region | 0–400 mm, 600–1350 mm | D_mol + D_turb_base ≈ 1.49 × 10⁻³ m²/s |
| Cavity (swirl) | 400–600 mm | D_mol + C_swirl × D_turb_base ≈ 4.09 × 10⁻³ m²/s |

---

## 5. Boundary Conditions

### 5.1 Inlet (z = 0)

The hydrogen enters through the inner core of the annular inlet:

$$c(r, 0) = \begin{cases} c_{\text{inlet,core}} & r < R_{H_2} = 12.5 \text{ mm} \\ 0 & r \geq R_{H_2} \end{cases}$$

The core inlet concentration is set to achieve the target bulk average:

$$c_{\text{inlet,core}} = \frac{c_{\text{target}}}{A_f}, \quad A_f = \left(\frac{R_{H_2}}{R}\right)^2$$

### 5.2 Outlet (z = L)

Zero-gradient (Neumann) boundary condition:

$$\frac{\partial c}{\partial z} = 0 \quad \text{at } z = L$$

### 5.3 Centreline (r = 0)

Symmetry condition:

$$\frac{\partial c}{\partial r} = 0 \quad \text{at } r = 0$$

### 5.4 Wall (r = R)

No-flux condition (impermeable wall):

$$\frac{\partial c}{\partial r} = 0 \quad \text{at } r = R$$

---

## 6. Numerical Method

### 6.1 Discretisation

The governing equation is discretised using the **Finite Volume Method** on a
structured Cartesian grid in the (r, z) plane.

- Spatial derivatives: central differences (2nd order)
- Radial terms: conservative cylindrical form to preserve mass
- Axial advection: first-order upwind (stable for high Péclet number)
- Time integration: explicit forward Euler with stability constraint

**Grid:** NR = 80 radial nodes × NZ = 220 axial nodes

Axial spacing:     Δz = 1350/220 ≈ 6.1 mm
Radial spacing:    Δr = 40/80 = 0.5 mm

### 6.2 Stability Criterion

The time step is controlled by both advection and diffusion limits:

$$\Delta t \leq \min\left(\frac{\Delta z}{2 u_z},\ \frac{(\min(\Delta r, \Delta z))^2}{4 D_{\text{eff}}}\right) \times 0.4$$

The factor 0.4 provides a safety margin below the CFL limit.

### 6.3 Steady-State Solution

The governing equation is integrated in pseudo-time until the solution converges
to a steady-state (t → ∞ analogue). Integration is performed for 3× the flow
residence time:

$$t_{\text{end}} = 3 \times \frac{L}{V_{NG}} \approx 0.51 \text{ s}$$

---

## 7. Post-Processing Metrics

### 7.1 Area-Weighted Mean Concentration

$$\bar{c}(z) = \frac{2}{R^2} \int_0^R c(r, z) \, r \, dr$$

Computed numerically using the trapezoidal rule.

### 7.2 Concentration Variance

$$\sigma^2(z) = \frac{2}{R^2} \int_0^R [c(r,z) - \bar{c}(z)]^2 \, r \, dr$$

### 7.3 Mixing Intensity

$$I_M(z) = 1 - \sqrt{\frac{\sigma^2(z)}{\sigma^2_{\max}(z)}}$$

where the theoretical maximum variance is:

$$\sigma^2_{\max} = \bar{c}(1 - \bar{c})$$

A value of I_M = 1 indicates perfect mixing; I_M = 0 indicates complete segregation.

### 7.4 Coefficient of Variation

$$\text{COV}(z) = \frac{\sigma(z)}{\bar{c}(z)}$$

### 7.5 Mixing Length (L₉₅)

The mixing length L₉₅ is defined as the axial distance from the cavity section
start (z = 400 mm) at which I_M first reaches 0.95:

$$L_{95} = z(I_M = 0.95) - z_{\text{cavity,start}}$$

### 7.6 Pressure Drop

From Liu et al. (2025) experimental measurements:

$$\Delta P \approx 37 \text{ Pa} \quad (0.037\% \text{ of operating pressure})$$

The velocity field is not fully resolved in this simplified model, so ΔP is
taken directly from the experimental reference.

---

## 8. Operating Conditions and Case Matrix

| Parameter | Value |
|-----------|-------|
| Operating pressure | 101,325 Pa (1 atm) |
| Temperature | 293 K (isothermal) |
| Natural gas velocity | 8.0 m/s |
| CH₄ density | 0.668 kg/m³ |
| H₂ density | 0.0824 kg/m³ |

| Case | H₂ Vol% | H₂ Velocity [m/s] | Target Mass Fraction |
|------|---------|-------------------|---------------------|
| 1    | 5%      | 4.31              | 0.0068 |
| 2    | 10%     | 9.10              | 0.0135 |
| 3    | 20%     | 20.48             | 0.0264 |
| 4    | 30%     | 35.10             | 0.0387 |

Target mass fractions are calculated from:

$$c_{\text{target}} = \frac{\rho_{H_2} \cdot \phi_{H_2}}{\rho_{H_2} \cdot \phi_{H_2} + \rho_{NG} \cdot (1 - \phi_{H_2})}$$

---

## 9. Calibration Approach

The two key calibration parameters are:

1. **ν_turb_base = 1.0 × 10⁻³ m²/s** — set to match the overall mixing length
   scale observed in Liu et al. (2025) for the base pipeline flow
2. **C_swirl = 2.8** — set to reproduce the ≈600–750 mm L₉₅ range reported in
   Liu et al. for 5–30% H₂ blending

These values are physically motivated: ν_turb_base corresponds to a turbulent
Reynolds number consistent with the pipe Reynolds number (~47,000), and C_swirl
reflects the experimentally observed factor of 2–3× mixing enhancement from
helical twisted passages in the literature.

---

## 10. Validation Criteria

Results are accepted as validated if they satisfy all of:

| Metric | Criterion |
|--------|-----------|
| Outlet concentration | Within 15% of target mass fraction |
| Mixing length L₉₅ | 550–800 mm (6.9–10.0 D) |
| Mixing intensity I_M | > 0.95 at outlet |
| COV | < 0.05 at outlet |

---

## 11. Limitations and Assumptions

1. **Plug flow velocity** — No radial velocity gradients. Real flow has a
   parabolic/turbulent profile that affects radial mixing.

2. **Simplified turbulence model** — Algebraic D_turb model does not capture
   k-ε dynamics, buoyancy effects, or swirl decay.

3. **2D axisymmetric** — Cannot capture azimuthal variations introduced by
   the 9 discrete twisted passages.

4. **Constant properties** — Density and viscosity assumed constant; no
   buoyancy-driven stratification.

5. **Steady-state assumption** — The pseudo-time integration assumes the flow
   reaches a unique steady state; transient effects not captured.

6. **Pressure drop** — Taken from experimental data, not computed from the
   velocity solution.

---

## 12. Software and Implementation

- **Language:** Python 3.x
- **Libraries:** NumPy (numerical), Matplotlib (visualisation), Pandas (data export)
- **Grid:** Uniform structured grid, 80 × 220 nodes
- **Output:** PNG figures (300 DPI), CSV axial profiles, JSON summary metrics

---

*Document prepared for BTech Final Year Thesis Submission*
*Simulation code: Liu et al. (2025) — 2D Axisymmetric Calibrated Model*
