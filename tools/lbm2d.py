"""Small 2D lattice-Boltzmann (D2Q9, TRT) channel solver for loss coefficients.

The domain is periodic across the channel (axis 0) with a uniform velocity
inlet on the left and a constant-pressure outlet on the right (Zou-He). Solid
cells use full-way bounce-back. ``solve`` runs to a steady (or, if the flow
sheds vortices, time-averaged) state and returns the mass-flux-weighted total
pressure at two planes, so a geometry's loss coefficient is

    K = (p0_upstream - p0_downstream) / (0.5 * rho * U^2).

Everything is in lattice units; K is dimensionless, so it transfers directly
to the physical geometry at the same Reynolds number. At Reynolds numbers of
a few hundred and up a Smagorinsky sub-grid viscosity (LES, ``smagorinsky``)
keeps the scheme stable; set it to 0 for laminar validation cases. The inlet
velocity ramps up over ``ramp_steps`` to avoid an impulsive start. Pure NumPy.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# D2Q9: (axis-1 "x" = flow direction, axis-0 "y" = periodic)
EX = np.array([0, 1, 0, -1, 0, 1, -1, -1, 1])
EY = np.array([0, 0, 1, 0, -1, 1, 1, -1, -1])
W = np.array([4 / 9] + [1 / 9] * 4 + [1 / 36] * 4)
OPP = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])
CS2 = 1 / 3


@dataclass
class Result:
    k_loss: float               # total-pressure loss coefficient on inlet velocity
    k_static: float             # static-pressure drop coefficient
    reynolds: float
    steps: int
    converged: bool
    ux: np.ndarray              # time-averaged velocity field (for plots)
    uy: np.ndarray


def equilibrium(rho, ux, uy):
    eu = EX[:, None, None] * ux + EY[:, None, None] * uy
    usq = ux * ux + uy * uy
    return W[:, None, None] * rho * (1 + 3 * eu + 4.5 * eu * eu - 1.5 * usq)


def solve(solid: np.ndarray, *, u_in=0.04, nu=0.01, upstream_plane=None,
          downstream_plane=None, max_steps=60000, check_every=1000, tol=2e-3,
          average_steps=6000, length_scale=None, smagorinsky=0.1,
          ramp_steps=3000) -> Result:
    """Run the channel to steady state.

    ``solid`` is a boolean (ny, nx) mask. ``length_scale`` (cells) sets the
    reported Reynolds number u_in * length_scale / nu.
    """
    ny, nx = solid.shape
    tau0 = 3 * nu + 0.5
    lam = 0.25                                   # TRT "magic" parameter
    cxx = (EX * EX)[:, None, None]
    cyy = (EY * EY)[:, None, None]
    cxy = (EX * EY)[:, None, None]
    rho = np.ones((ny, nx))
    ux = np.full((ny, nx), u_in)
    uy = np.zeros((ny, nx))
    ux[solid] = 0
    f = equilibrium(rho, ux, uy)
    fluid = ~solid
    a = upstream_plane if upstream_plane is not None else 4
    b = downstream_plane if downstream_plane is not None else nx - 5
    history, avg_ux, avg_uy, avg_n = [], np.zeros((ny, nx)), np.zeros((ny, nx)), 0
    sums = np.zeros(2)
    converged = False
    step = 0
    for step in range(1, max_steps + 1):
        u_now = u_in * min(1.0, step / ramp_steps) if ramp_steps else u_in
        rho = f.sum(axis=0)
        ux = (f * EX[:, None, None]).sum(axis=0) / rho
        uy = (f * EY[:, None, None]).sum(axis=0) / rho
        feq = equilibrium(rho, ux, uy)
        if smagorinsky > 0:
            neq = f - feq
            pxx, pyy, pxy = (neq * cxx).sum(0), (neq * cyy).sum(0), (neq * cxy).sum(0)
            q = np.sqrt(pxx * pxx + pyy * pyy + 2 * pxy * pxy)
            tau = 0.5 * (tau0 + np.sqrt(tau0 * tau0 + 18 * np.sqrt(2) *
                                        smagorinsky ** 2 * q / rho))
        else:
            tau = tau0
        omega_p = 1 / tau
        omega_m = 1 / (lam / (tau - 0.5) + 0.5)
        fp, fm = 0.5 * (f + f[OPP]), 0.5 * (f - f[OPP])
        ep, em = 0.5 * (feq + feq[OPP]), 0.5 * (feq - feq[OPP])
        post = f - omega_p * (fp - ep) - omega_m * (fm - em)
        post[:, solid] = f[OPP][:, solid]        # full-way bounce-back
        for i in range(9):                        # streaming (periodic in y)
            f[i] = np.roll(np.roll(post[i], EX[i], axis=1), EY[i], axis=0)
        # Zou-He velocity inlet (x = 0)
        c = f[:, :, 0]
        r_in = (c[0] + c[2] + c[4] + 2 * (c[3] + c[6] + c[7])) / (1 - u_now)
        c[1] = c[3] + 2 / 3 * r_in * u_now
        c[5] = c[7] - 0.5 * (c[2] - c[4]) + r_in * u_now / 6
        c[8] = c[6] + 0.5 * (c[2] - c[4]) + r_in * u_now / 6
        # Zou-He pressure outlet (x = nx - 1), rho = 1
        c = f[:, :, -1]
        u_out = -1 + (c[0] + c[2] + c[4] + 2 * (c[1] + c[5] + c[8]))
        c[3] = c[1] - 2 / 3 * u_out
        c[7] = c[5] + 0.5 * (c[2] - c[4]) - u_out / 6
        c[6] = c[8] - 0.5 * (c[2] - c[4]) - u_out / 6
        if step % check_every == 0 and step > ramp_steps:
            k0, ks = _planes(f, fluid, a, b, u_in)
            history.append(k0)
            if not np.isfinite(k0):
                raise FloatingPointError('LBM diverged; raise nu or lower u_in')
            if len(history) >= 4:
                recent = history[-4:]
                if (max(recent) - min(recent)) <= tol * abs(np.mean(recent)):
                    converged = True
        if converged or step > max_steps - average_steps:
            k0, ks = _planes(f, fluid, a, b, u_in)
            sums += (k0, ks)
            avg_ux += ux
            avg_uy += uy
            avg_n += 1
            if converged and avg_n >= min(average_steps, 2000):
                break
    k0, ks = sums / max(avg_n, 1)
    re = u_in * (length_scale or ny) / nu
    return Result(float(k0), float(ks), float(re), step, converged,
                  avg_ux / max(avg_n, 1), avg_uy / max(avg_n, 1))


def _planes(f, fluid, a, b, u_in):
    """Mass-flux-weighted total pressure and mean static pressure at two planes."""
    out = []
    for x in (a, b):
        g = f[:, :, x]
        rho = g.sum(axis=0)
        ux = (g * EX[:, None]).sum(axis=0) / rho
        uy = (g * EY[:, None]).sum(axis=0) / rho
        m = fluid[:, x]
        p = CS2 * rho[m]
        p0 = p + 0.5 * rho[m] * (ux[m] ** 2 + uy[m] ** 2)
        flux = np.clip(rho[m] * ux[m], 1e-12, None)
        out.append(((p0 * flux).sum() / flux.sum(), p.mean()))
    q = 0.5 * u_in * u_in
    return (out[0][0] - out[1][0]) / q, (out[0][1] - out[1][1]) / q


def solve_periodic(solid: np.ndarray, *, u_target=0.04, nu=0.01, smagorinsky=0.1,
                   max_steps=120000, check_every=500, settle_steps=20000,
                   average_steps=30000, length_scale=None) -> Result:
    """Fully periodic domain driven by a body force along x (axis 1).

    No inlet/outlet boundaries, so no acoustic reflections. The force is
    adjusted until the mean fluid velocity matches ``u_target``; the loss of
    one repeat of the geometry is then the force times the domain length, so

        K = F * nx / (0.5 * rho * U^2)

    is the total-pressure loss coefficient per geometric period (e.g. one
    louvre row with ``nx`` cells of mixing length). After ``settle_steps``
    the force is frozen and K is averaged over ``average_steps``.
    """
    ny, nx = solid.shape
    fluid = ~solid
    tau0 = 3 * nu + 0.5
    lam = 0.25
    cxx, cyy, cxy = ((EX * EX)[:, None, None], (EY * EY)[:, None, None],
                     (EX * EY)[:, None, None])
    rho = np.ones((ny, nx))
    ux = np.where(solid, 0.0, u_target)
    uy = np.zeros((ny, nx))
    f = equilibrium(rho, ux, uy)
    # Initial force guess: a modest loss coefficient over the domain.
    force = 2.0 * 0.5 * u_target ** 2 / nx
    acc_k = acc_ux = 0.0
    avg_ux, avg_uy, n_avg = np.zeros((ny, nx)), np.zeros((ny, nx)), 0
    step = 0
    for step in range(1, max_steps + 1):
        rho = f.sum(axis=0)
        ux = (f * EX[:, None, None]).sum(axis=0) / rho + 0.5 * force / rho
        uy = (f * EY[:, None, None]).sum(axis=0) / rho
        feq = equilibrium(rho, ux, uy)
        if smagorinsky > 0:
            neq = f - feq
            pxx, pyy, pxy = (neq * cxx).sum(0), (neq * cyy).sum(0), (neq * cxy).sum(0)
            q = np.sqrt(pxx * pxx + pyy * pyy + 2 * pxy * pxy)
            tau = 0.5 * (tau0 + np.sqrt(tau0 * tau0 + 18 * np.sqrt(2) *
                                        smagorinsky ** 2 * q / rho))
        else:
            tau = tau0
        omega_p = 1 / tau
        omega_m = 1 / (lam / (tau - 0.5) + 0.5)
        fp, fm = 0.5 * (f + f[OPP]), 0.5 * (f - f[OPP])
        ep, em = 0.5 * (feq + feq[OPP]), 0.5 * (feq - feq[OPP])
        post = f - omega_p * (fp - ep) - omega_m * (fm - em)
        # Guo forcing, split over the TRT symmetric/antisymmetric parts.
        eu = EX[:, None, None] * ux + EY[:, None, None] * uy
        src = W[:, None, None] * (3 * (EX[:, None, None] - ux) + 9 * eu * EX[:, None, None]) * force
        s_sym, s_anti = 0.5 * (src + src[OPP]), 0.5 * (src - src[OPP])
        post += ((1 - 0.5 * omega_p) * s_sym + (1 - 0.5 * omega_m) * s_anti) * fluid
        post[:, solid] = f[OPP][:, solid]
        for i in range(9):
            f[i] = np.roll(np.roll(post[i], EX[i], axis=1), EY[i], axis=0)
        if step % check_every == 0:
            mean_u = ux[fluid].mean() * fluid.mean()   # superficial (per total area)
            if not np.isfinite(mean_u):
                raise FloatingPointError('LBM diverged; raise nu or lower u_target')
            if step < settle_steps:
                # Steer the force toward the target flow (loss ~ U^2).
                force *= (u_target / max(mean_u, 1e-6)) ** 1.5
        if step > settle_steps:
            mean_u = (ux * fluid).sum() / (ny * nx)
            acc_ux += mean_u
            n_avg += 1
            avg_ux += ux
            avg_uy += uy
            if n_avg >= average_steps:
                break
    u_mean = acc_ux / max(n_avg, 1)
    k = force * nx / (0.5 * u_mean * u_mean)
    re = u_mean * (length_scale or ny) / nu
    return Result(float(k), float(k), float(re), step, n_avg >= average_steps,
                  avg_ux / max(n_avg, 1), avg_uy / max(n_avg, 1))
