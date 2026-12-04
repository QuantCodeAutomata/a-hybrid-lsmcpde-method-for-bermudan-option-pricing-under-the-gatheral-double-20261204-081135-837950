"""Hybrid LSMC-PDE method for Bermudan puts under the GDMR model (Sections 3-4, Algorithm 1).

Conditional on a simulated variance path, the log-price increment over [t_n, t_{n+1}] is Gaussian with mean
Z_n + I_n and variance B_n, so the one-step continuation is a Fourier-multiplier propagation of the next-date
value surface on a log-price grid; the dependence on the variance state is fitted by regression on the
10-term cubic basis in (v, v').
"""

import numpy as np
from scipy import fft as sfft

from src import config
from src.model import GDMRParams


def log_price_grid(s0: float, strike: float, n_s: int = config.N_S) -> tuple[np.ndarray, float]:
    """Uniform log-price grid y_i on [log(0.30 S_0), log(3.5 max(S_0, K))] (Section 5.1); returns (y, dy)."""
    y_min = np.log(config.GRID_LOWER_FRACTION * s0)
    y_max = np.log(config.GRID_UPPER_FACTOR * max(s0, strike))
    y = np.linspace(y_min, y_max, n_s)
    return y, float(y[1] - y[0])


def hybrid_basis(v: np.ndarray, w: np.ndarray, v_max: float, w_max: float) -> np.ndarray:
    """10-term complete cubic basis in y~ = min(v, v_max)/v_max, z~ = min(v', w_max)/w_max (Section 5.1)."""
    y = np.minimum(v, v_max) / v_max
    z = np.minimum(w, w_max) / w_max
    cols = [np.ones_like(y), y, z, y * y, y * z, z * z, y ** 3, y * y * z, y * z * z, z ** 3]
    return np.stack(cols, axis=1)


def truncated_inverse_solve(
    gram: np.ndarray, rhs: np.ndarray, r_trunc: float = config.TRUNCATION_R,
    rank_safe: bool = False, rcond: float = config.RANK_SAFE_RCOND,
) -> np.ndarray:
    """Return [A]_R^{-1} b, Eq. (13)-(14): A^{-1} b if A is invertible and ||A^{-1}||_2 <= R, else 0.

    With rank_safe=True (v' constant, rank-deficient Gram matrix) the Moore-Penrose pseudo-inverse is used.
    """
    if rank_safe:
        return np.linalg.pinv(gram, rcond=rcond, hermitian=True) @ rhs
    try:
        inverse = np.linalg.inv(gram)
    except np.linalg.LinAlgError:
        return np.zeros_like(rhs)
    if not np.all(np.isfinite(inverse)) or np.linalg.norm(inverse, 2) > r_trunc:
        return np.zeros_like(rhs)
    return inverse @ rhs


def _propagate(
    g: np.ndarray, omega: np.ndarray, z_plus_i: np.ndarray, b: np.ndarray, workers: int,
    g_hat: np.ndarray | None = None,
) -> np.ndarray:
    """u = Re(IFFT(FFT(g) exp(i omega (Z+I) - omega^2 B / 2))) for every path (Eq. (12)); g is not pre-shifted."""
    if g_hat is None:
        g_hat = sfft.fft(g, axis=1, workers=workers)
    psi = 1j * omega[None, :] * z_plus_i[:, None] - 0.5 * omega[None, :] ** 2 * b[:, None]
    return sfft.ifft(g_hat * np.exp(psi), axis=1, workers=workers).real


def hybrid_price(
    paths: dict[str, np.ndarray], p: GDMRParams, strike: float, maturity: float,
    n_s: int = config.N_S, r_trunc: float = config.TRUNCATION_R, vol_quantile: float = config.VOL_QUANTILE,
    rank_safe: bool = False, report_continuation: bool = False, return_curve: bool = False,
    chunk: int = config.HYBRID_CHUNK, workers: int = config.FFT_WORKERS,
) -> dict:
    """Hybrid LSMC-PDE estimator of a Bermudan put (Algorithm 1) from simulated variance paths.

    paths: output of `simulate_gdmr(..., with_asset=False)` with keys 'v', 'w' (N, M+1) and 'Z', 'I', 'B' (N, M).
    report_continuation=True returns the time-zero continuation value (no exercise at t_0, Section 6.2),
    otherwise V_0 = max(h_0(S_0), C_0(S_0)) (Eq. (15)).
    Returns {'price', 'se', 'continuation'} and, with return_curve=True, 'grid_s' and 'curve' (the averaged
    first-step pre-surface C_0(s_i) on the asset grid).
    """
    v, w = paths["v"], paths["w"]
    zz, ii, bb = paths["Z"], paths["I"], paths["B"]
    n_paths, m = zz.shape
    disc = np.exp(-p.r * maturity / m)
    y, dy = log_price_grid(p.s0, strike, n_s)
    s_grid = np.exp(y)
    payoff = np.maximum(strike - s_grid, 0.0)
    omega = 2.0 * np.pi * sfft.fftfreq(n_s, d=dy)
    v_max = float(np.quantile(v[:, 1:], vol_quantile))
    w_max = float(np.quantile(w[:, 1:], vol_quantile))
    payoff_hat = sfft.fft(payoff)

    def basis(n: int, idx: slice) -> np.ndarray:
        return hybrid_basis(v[idx, n], w[idx, n], v_max, w_max)

    def pre_surface(n: int, idx: slice, coef_next: np.ndarray | None) -> np.ndarray:
        """Pre-surface C_n^j(s_i) of the paths in idx on [t_n, t_{n+1}] given the fitted V_{n+1}."""
        count = idx.stop - idx.start
        zi = zz[idx, n] + ii[idx, n]
        if coef_next is None:  # n + 1 == M: terminal payoff, FFT shared by all paths
            u = _propagate(None, omega, zi, bb[idx, n], workers, g_hat=np.broadcast_to(payoff_hat, (count, n_s)))
        else:
            g = np.maximum(payoff[None, :], basis(n + 1, idx) @ coef_next)
            u = _propagate(g, omega, zi, bb[idx, n], workers)
        return disc * u

    chunks = [slice(a, min(a + chunk, n_paths)) for a in range(0, n_paths, chunk)]
    coef_next: np.ndarray | None = None
    for n in range(m - 1, 0, -1):
        gram = np.zeros((10, 10))
        rhs = np.zeros((10, n_s))
        for idx in chunks:
            phi = basis(n, idx)
            gram += phi.T @ phi
            rhs += phi.T @ pre_surface(n, idx, coef_next)
        coef_next = truncated_inverse_solve(gram / n_paths, rhs / n_paths, r_trunc, rank_safe)

    pos = (np.log(p.s0) - y[0]) / dy
    i0 = int(np.clip(np.floor(pos), 0, n_s - 2))
    frac = pos - i0
    per_path = np.empty(n_paths)
    curve = np.zeros(n_s)
    for idx in chunks:
        chat = pre_surface(0, idx, coef_next)
        per_path[idx] = (1.0 - frac) * chat[:, i0] + frac * chat[:, i0 + 1]
        curve += chat.sum(axis=0)
    continuation = float(per_path.mean())
    result = {
        "continuation": continuation,
        "price": continuation if report_continuation else max(max(strike - p.s0, 0.0), continuation),
        "se": float(per_path.std(ddof=1) / np.sqrt(n_paths)),
    }
    if return_curve:
        result["grid_s"] = s_grid
        result["curve"] = curve / n_paths
    return result
