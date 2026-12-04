"""GDMR model parameters, Brownian projection (Eqs. (3)-(4)) and parameter builders."""

from typing import NamedTuple

import numpy as np

from src import config


class GDMRParams(NamedTuple):
    """Parameters of the risk-neutral GDMR dynamics, Eq. (1)."""

    s0: float
    v0: float
    w0: float  # initial v'
    r: float
    kappa1: float
    kappa2: float
    theta: float
    xi1: float
    xi2: float
    delta1: float
    delta2: float
    rho12: float
    rho13: float
    rho23: float


def correlation_matrix(p: GDMRParams) -> np.ndarray:
    """Correlation matrix of (W1, W2, W3)."""
    return np.array([[1.0, p.rho12, p.rho13], [p.rho12, 1.0, p.rho23], [p.rho13, p.rho23, 1.0]])


def check_positive_definite(p: GDMRParams) -> None:
    """Raise if the correlation matrix is not positive definite."""
    eigenvalues = np.linalg.eigvalsh(correlation_matrix(p))
    if eigenvalues.min() <= 0.0:
        raise ValueError(f"correlation matrix is not positive definite: {eigenvalues}")


def projection_coefficients(p: GDMRParams) -> tuple[float, float, float]:
    """Return (beta_2, beta_3, sigma_perp^2) of dW1 = beta_2 dW2 + beta_3 dW3 + sigma_perp dB (Eqs. (3)-(4))."""
    den = 1.0 - p.rho23 ** 2
    beta2 = (p.rho12 - p.rho13 * p.rho23) / den
    beta3 = (p.rho13 - p.rho12 * p.rho23) / den
    sigma_perp2 = (1.0 - p.rho12 ** 2 - p.rho13 ** 2 - p.rho23 ** 2 + 2.0 * p.rho12 * p.rho13 * p.rho23) / den
    return beta2, beta3, sigma_perp2


def cholesky_w2_w3_w1(p: GDMRParams) -> np.ndarray:
    """Lower Cholesky factor of the correlation matrix ordered (W2, W3, W1).

    Its leading 2x2 block is the Cholesky factor of the (W2, W3) correlation, so the
    variance-only simulation (hybrid method) uses the first two columns.
    """
    order = [1, 2, 0]
    corr = correlation_matrix(p)[np.ix_(order, order)]
    return np.linalg.cholesky(corr)


def gdmr_params(s0: float = config.S0) -> GDMRParams:
    """Table 1 parameter set of the GDMR model."""
    p = GDMRParams(s0, config.V0, config.W0, config.RATE, config.KAPPA1, config.KAPPA2, config.THETA,
                   config.XI1, config.XI2, config.DELTA1, config.DELTA2, config.RHO12, config.RHO13, config.RHO23)
    check_positive_definite(p)
    return p


def heston_params(s0: float, v0: float, kappa: float, theta: float, xi: float, rho: float, r: float) -> GDMRParams:
    """Heston specialization of the GDMR model (Section 6): xi_2 = 0, v'_0 = theta, delta_i = 1/2, rho_13 = rho_23 = 0."""
    return GDMRParams(s0, v0, theta, r, kappa, config.HESTON_AUX_KAPPA2, theta, xi, 0.0,
                      config.HESTON_AUX_DELTA, config.HESTON_AUX_DELTA, rho, 0.0, 0.0)
