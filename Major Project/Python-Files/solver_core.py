"""
solver_core.py — Steady-State Spatial Marching Solver
======================================================
Solves the 2D axisymmetric steady-state species transport equation using
implicit radial diffusion + spatial marching (z = 0 → L).

Physics (high-Pe steady state, axial diffusion neglected):
    V_NG * dc/dz = D_eff(z) / r * d(r * dc/dr)/dr

At each z-step, solves a tridiagonal system (implicit for stability).
Fully vectorized, typically runs in < 1 second per case.

Reference: Liu et al. (2025), Int. J. Hydrogen Energy, 151817
"""

import numpy as np
import time
from scipy.linalg import solve_banded


def build_diffusivity_field(z, Z_CAV_START, Z_CAV_END, D_MOL, D_TURB_BASE, C_SWIRL):
    """Build the 1D effective diffusivity profile along z."""
    D_TURB_CAVITY = C_SWIRL * D_TURB_BASE
    return np.where(
        (z >= Z_CAV_START) & (z <= Z_CAV_END),
        D_MOL + D_TURB_CAVITY,
        D_MOL + D_TURB_BASE
    )


def _build_banded(r, dr, alpha):
    """
    Build the banded matrix for the implicit step:
        (I - alpha * L) * c_new = c_old

    where L is the discrete cylindrical Laplacian (Neumann BCs at both ends).

    Discretisation:
      Interior (i=1..NR-2):
        lo[i] = -alpha * r_{i-1/2} / (r[i] * dr²)
        di[i] =  1 + alpha * (r_{i+1/2} + r_{i-1/2}) / (r[i] * dr²)
        up[i] = -alpha * r_{i+1/2} / (r[i] * dr²)

      Centerline (i=0) — FVM, L'Hopital limit gives factor 4:
        di[0] = 1 + 4*alpha/dr²
        up[0] = -4*alpha/dr²

      Wall (i=NR-1) — zero external flux (ghost-cell Neumann):
        lo[NR-1] = -alpha * r_{NR-3/2} / (r[NR-1] * dr²)
        di[NR-1] =  1 + alpha * r_{NR-3/2} / (r[NR-1] * dr²)

    Scipy solve_banded banded storage (l=u=1):
        ab[0, j] = a[j-1, j]  →  ab[0, 1:]  = up[:-1]
        ab[1, j] = a[j,   j]  →  ab[1, :]   = di[:]
        ab[2, j] = a[j+1, j]  →  ab[2, :-1] = lo[1:]
    """
    NR = len(r)
    r_plus  = r + 0.5 * dr
    r_minus = r - 0.5 * dr

    lo = np.zeros(NR)
    di = np.ones(NR)
    up = np.zeros(NR)

    # Interior nodes i = 1 .. NR-2
    for i in range(1, NR - 1):
        cl = alpha * r_minus[i] / (r[i] * dr**2)
        cr = alpha * r_plus[i]  / (r[i] * dr**2)
        lo[i] = -cl
        di[i] =  1.0 + cl + cr
        up[i] = -cr

    # Centerline i = 0 (FVM: 2×d²c/dr² with ghost cell → factor 4)
    coeff_c = 4.0 * alpha / dr**2
    di[0] = 1.0 + coeff_c
    up[0] = -coeff_c
    lo[0] = 0.0

    # Wall i = NR-1 (zero-flux ghost: only left face flux counts)
    coeff_w = alpha * r_minus[NR - 1] / (r[NR - 1] * dr**2)
    lo[NR - 1] = -coeff_w
    di[NR - 1] =  1.0 + coeff_w
    up[NR - 1] =  0.0

    # Pack into scipy banded format
    ab = np.zeros((3, NR))
    ab[0, 1:]  = up[:-1]   # upper: ab[0,j] = a[j-1,j] = up[j-1]
    ab[1, :]   = di[:]     # main diagonal
    ab[2, :-1] = lo[1:]    # lower: ab[2,j] = a[j+1,j] = lo[j+1]

    return ab


def _make_banded_cache(r, dr, D_field, dz, V_NG):
    """Pre-build banded matrices for unique D values (usually 2: base + cavity)."""
    unique_D = np.unique(D_field)
    cache = {}
    for D in unique_D:
        alpha = D * dz / V_NG
        cache[D] = _build_banded(r, dr, alpha)
    return cache


def run_solver(NR, NZ, r, z, D_field, V_NG, C_INLET_CORE, R_H2,
               T_END_FACTOR=3.0, MAX_STEPS=60000, print_progress=True):
    """
    Run the steady-state 2D axisymmetric spatial marching solver.

    Marches from z=0 (inlet) to z=L (outlet).
    At each z-step, solves an implicit tridiagonal system for radial diffusion.
    Always numerically stable; typically ~0.1 s per case.

    Parameters
    ----------
    NR, NZ      : grid dimensions
    r, z        : 1D coordinate arrays [m]
    D_field     : 1D effective diffusivity along z [m²/s]
    V_NG        : axial velocity [m/s]
    C_INLET_CORE: inlet H2 mass fraction in core region [-]
    R_H2        : H2 core radius [m]
    T_END_FACTOR, MAX_STEPS : unused (kept for API compatibility)

    Returns
    -------
    c         : (NR, NZ) steady-state concentration field
    runtime_s : wall-clock time [s]
    """
    dz = z[1] - z[0]
    dr = r[1] - r[0]
    R  = r[-1]

    r_H2_idx = int(np.searchsorted(r, R_H2))

    if print_progress:
        Pe_ax = V_NG * z[-1] / np.max(D_field)
        print(f"  Grid spacing       : dr={dr*1000:.3f}mm, dz={dz*1000:.3f}mm")
        print(f"  Axial Peclet No.   : {Pe_ax:.0f} (axial diffusion neglected)")
        print(f"  Marching steps     : {NZ-1}")

    # Pre-build tridiagonal matrices (one per unique diffusivity)
    ab_cache = _make_banded_cache(r, dr, D_field, dz, V_NG)

    # Initialize concentration field
    c = np.zeros((NR, NZ))
    c[:r_H2_idx, 0] = C_INLET_CORE

    PRINT_EVERY = max(1, (NZ - 1) // 10)
    start_time = time.time()
    if print_progress:
        print(f"\n  Starting spatial march...")

    # March z = 0 → NZ-2
    for k in range(NZ - 1):
        # Pick diffusivity at this step (average of k and k+1 positions)
        D_here = 0.5 * (D_field[k] + D_field[k + 1])

        # Get pre-built banded matrix (nearest unique D)
        nearest_D = min(ab_cache.keys(), key=lambda x: abs(x - D_here))
        ab = ab_cache[nearest_D]

        # Solve (I - alpha*L) c_new = c_old
        c[:, k + 1] = np.clip(solve_banded((1, 1), ab, c[:, k]), 0.0, 1.0)

        if print_progress and (k + 1) % PRINT_EVERY == 0:
            elapsed = time.time() - start_time
            pct = (k + 1) / (NZ - 1) * 100
            eta = elapsed / (k + 1) * ((NZ - 1) - (k + 1))
            c_mean_k = 2.0 / R**2 * np.trapz(c[:, k + 1] * r, r)
            print(f"  z={z[k+1]*1000:6.1f}mm ({pct:5.1f}%) | "
                  f"Elapsed:{elapsed:.2f}s | ETA:{eta:.2f}s | "
                  f"c_mean={c_mean_k:.5f}")

    runtime_s = time.time() - start_time
    if print_progress:
        print(f"\n  Spatial march complete in {runtime_s:.2f} s")

    return c, runtime_s


def compute_metrics(c, r, z, R):
    """
    Compute axial profiles of mixing metrics from concentration field c(r, z).

    Returns
    -------
    c_mean : area-weighted mean H2 mass fraction
    c_var  : area-weighted concentration variance
    I_M    : mixing intensity  I_M = 1 - sqrt(σ²/σ²_max)
    COV    : coefficient of variation  COV = σ / c_mean
    """
    NZ = len(z)
    c_mean = np.zeros(NZ)
    c_var  = np.zeros(NZ)
    I_M    = np.zeros(NZ)
    COV    = np.zeros(NZ)

    for k in range(NZ):
        profile = c[:, k]
        c_mean[k] = 2.0 / R**2 * np.trapz(profile * r, r)
        dev = profile - c_mean[k]
        c_var[k]  = max(2.0 / R**2 * np.trapz(dev**2 * r, r), 0.0)
        sigma2_max = c_mean[k] * (1.0 - c_mean[k])
        if sigma2_max > 1e-14:
            I_M[k] = 1.0 - np.sqrt(c_var[k] / sigma2_max)
        else:
            I_M[k] = 1.0
        if c_mean[k] > 1e-10:
            COV[k] = np.sqrt(c_var[k]) / c_mean[k]

    return np.clip(I_M, 0.0, 1.0), COV, c_mean, c_var


def find_L95(z, I_M, Z_CAVITY_START):
    """Return mixing length L95 [mm] measured from cavity start."""
    idx_cav = int(np.searchsorted(z, Z_CAVITY_START))
    for k in range(idx_cav, len(z)):
        if I_M[k] >= 0.95:
            return (z[k] - Z_CAVITY_START) * 1000.0
    return (z[-1] - Z_CAVITY_START) * 1000.0
