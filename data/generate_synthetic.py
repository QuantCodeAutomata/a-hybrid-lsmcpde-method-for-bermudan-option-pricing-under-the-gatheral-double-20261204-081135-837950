"""Simulation of the GDMR state on a uniform Euler grid (Section 4.2).

Variance factors use the positivity-preserving truncated Euler scheme; the asset uses
a log-Euler step with correlated Brownian increments. Only the states at the exercise
dates (and, for the hybrid method, the interval statistics Z, I, B) are stored.
"""

import numpy as np

from src.model import GDMRParams, cholesky_w2_w3_w1, projection_coefficients

DEFAULT_BATCH = 50_000


def _simulate_batch(
    p: GDMRParams, maturity: float, n_intervals: int, substeps: int, n_paths: int,
    rng: np.random.Generator, with_asset: bool,
) -> dict[str, np.ndarray]:
    """Simulate one batch of paths; see `simulate_gdmr` for the returned keys."""
    dt = maturity / (n_intervals * substeps)
    sqdt = np.sqrt(dt)
    chol = cholesky_w2_w3_w1(p)
    beta2, beta3, sigma_perp2 = projection_coefficients(p)
    ncomp = 3 if with_asset else 2
    v = np.full(n_paths, p.v0)
    w = np.full(n_paths, p.w0)
    out: dict[str, np.ndarray] = {"v": np.empty((n_paths, n_intervals + 1)), "w": np.empty((n_paths, n_intervals + 1))}
    out["v"][:, 0], out["w"][:, 0] = v, w
    if with_asset:
        out["S"] = np.empty((n_paths, n_intervals + 1))
        out["S"][:, 0] = p.s0
        log_s = np.full(n_paths, np.log(p.s0))
    else:
        out["Z"] = np.empty((n_paths, n_intervals))
        out["I"] = np.empty((n_paths, n_intervals))
        out["B"] = np.empty((n_paths, n_intervals))
    for i in range(n_intervals):
        normals = rng.standard_normal((substeps, ncomp, n_paths)) * sqdt
        z_acc = np.zeros(n_paths)
        a_acc = np.zeros(n_paths)  # sum of vbar*dtau over the interval
        for s in range(substeps):
            dw2 = normals[s, 0]
            dw3 = chol[1, 0] * normals[s, 0] + chol[1, 1] * normals[s, 1]
            wbar = np.maximum(w, 0.0)
            vbar = np.maximum(v, 0.0)
            sqv = np.sqrt(vbar)
            if with_asset:
                dw1 = chol[2, 0] * normals[s, 0] + chol[2, 1] * normals[s, 1] + chol[2, 2] * normals[s, 2]
                log_s += (p.r - 0.5 * vbar) * dt + sqv * dw1
            else:
                z_acc += sqv * (beta2 * dw2 + beta3 * dw3)
                a_acc += vbar
            w = np.maximum(w + p.kappa2 * (p.theta - wbar) * dt + p.xi2 * wbar ** p.delta2 * dw3, 0.0)
            v = np.maximum(v + p.kappa1 * (wbar - vbar) * dt + p.xi1 * vbar ** p.delta1 * dw2, 0.0)
        out["v"][:, i + 1], out["w"][:, i + 1] = v, w
        if with_asset:
            out["S"][:, i + 1] = np.exp(log_s)
        else:
            a_acc *= dt
            out["Z"][:, i] = z_acc
            out["I"][:, i] = p.r * (maturity / n_intervals) - 0.5 * a_acc
            out["B"][:, i] = sigma_perp2 * a_acc
    return out


def simulate_gdmr(
    p: GDMRParams, maturity: float, n_intervals: int, substeps: int, n_paths: int,
    rng: np.random.Generator, with_asset: bool, batch: int = DEFAULT_BATCH,
) -> dict[str, np.ndarray]:
    """Simulate GDMR paths on a uniform Euler grid of n_intervals*substeps steps over [0, maturity].

    Returns arrays with one row per path:
      'v', 'w': variance states (v, v') at the n_intervals+1 exercise dates t_0..t_M;
      with_asset=True: 'S', asset price at the exercise dates (log-Euler, 3D correlated increments);
      with_asset=False: 'Z', 'I', 'B' of shape (n_paths, n_intervals), the per-interval statistics
      Z_n = sum sqrt(vbar)(beta_2 dW2 + beta_3 dW3), I_n = sum (r - vbar/2) dtau, B_n = sigma_perp^2 sum vbar dtau
      (left-point rule, Section 4.2).
    """
    if min(n_intervals, substeps, n_paths) < 1 or maturity <= 0:
        raise ValueError("n_intervals, substeps, n_paths must be >= 1 and maturity > 0")
    parts = []
    for start in range(0, n_paths, batch):
        parts.append(_simulate_batch(p, maturity, n_intervals, substeps, min(batch, n_paths - start), rng, with_asset))
    if len(parts) == 1:
        return parts[0]
    return {key: np.concatenate([part[key] for part in parts], axis=0) for key in parts[0]}
