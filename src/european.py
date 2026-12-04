"""European puts under the Heston specialization: Lewis reference prices and MC estimators (Section 6.1)."""

import numpy as np
from scipy import integrate
from scipy.special import ndtr

from src import config
from src.model import GDMRParams


def _heston_char_fn(z: complex, t: float, p: GDMRParams) -> complex:
    """phi_T(z) = exp(H1 + H2 v_0) with H1, H2, d, g as printed in Appendix C.1 (z replaces u)."""
    kappa, theta, xi, rho, r = p.kappa1, p.theta, p.xi1, p.rho12, p.r
    b = kappa - rho * xi * 1j * z
    d = -np.sqrt((rho * xi * 1j * z - kappa) ** 2 - xi ** 2 * (-1j * z - z ** 2) + 0j)
    g = (b + d) / (b - d)
    e = np.exp(d * t)
    h1 = 1j * r * z * t + (kappa * theta / xi ** 2) * ((b + d) * t - 2.0 * np.log((1.0 - g * e) / (1.0 - g)))
    h2 = (b + d) / xi ** 2 * (1.0 - e) / (1.0 - g * e)
    return np.exp(h1 + h2 * p.v0)


def lewis_put_price(strike: float, maturity: float, p: GDMRParams, limit: int = config.LEWIS_QUAD_LIMIT) -> float:
    """Heston European put by the Lewis Fourier formula (Appendix C.1) and put-call parity.

    C_0 = S_0 - e^{-rT} sqrt(S_0 K)/pi * int_0^inf Re[e^{iu log(S_0/K)} phi_T(u - i/2)] / (u^2 + 1/4) du.
    """
    s0 = p.s0
    log_moneyness = np.log(s0 / strike)

    def integrand(u: float) -> float:
        value = np.exp(1j * u * log_moneyness) * _heston_char_fn(u - 0.5j, maturity, p)
        return float(value.real / (u * u + 0.25))

    integral, _ = integrate.quad(integrand, 0.0, np.inf, limit=limit)
    call = s0 - np.exp(-p.r * maturity) * np.sqrt(s0 * strike) / np.pi * integral
    return float(call + strike * np.exp(-p.r * maturity) - s0)


def conditional_mc_put(m0: np.ndarray, b0: np.ndarray, strike: float, rate: float, maturity: float) -> float:
    """Conditional MC estimator, Eq. (9): mean over paths of the conditional Black-Scholes-type put price."""
    positive = b0 > 0.0
    sqrt_b = np.sqrt(np.where(positive, b0, 1.0))
    d1 = (m0 - np.log(strike) + b0) / sqrt_b
    d2 = d1 - sqrt_b
    smooth = strike * ndtr(-d2) - np.exp(m0 + 0.5 * b0) * ndtr(-d1)
    degenerate = np.maximum(strike - np.exp(m0), 0.0)
    return float(np.exp(-rate * maturity) * np.where(positive, smooth, degenerate).mean())


def plain_mc_put(m0: np.ndarray, b0: np.ndarray, strike: float, rate: float, maturity: float, xi: np.ndarray) -> float:
    """Plain MC estimator: S_T = exp(m_0 + sqrt(B_0) xi), xi ~ N(0,1) (Section 6.1)."""
    s_t = np.exp(m0 + np.sqrt(b0) * xi)
    return float(np.exp(-rate * maturity) * np.maximum(strike - s_t, 0.0).mean())
