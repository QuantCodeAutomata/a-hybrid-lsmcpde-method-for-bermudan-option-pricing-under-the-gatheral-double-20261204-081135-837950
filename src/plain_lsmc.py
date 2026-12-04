"""Plain Longstaff-Schwartz LSMC with the 16-term basis of Section 5.1."""

import numpy as np

from src.model import GDMRParams


def plain_basis(s: np.ndarray, v: np.ndarray, w: np.ndarray, strike: float, s0: float, theta: float) -> np.ndarray:
    """16-term basis 1, x, y, z, x^2, y^2, z^2, xy, xz, yz, x^3, y^3, z^3, p, p^2, p^3 (Section 5.1).

    x = S/S_0, y = v/theta, z = v'/theta, p = (K - S)^+ / K.
    """
    x, y, z = s / s0, v / theta, w / theta
    p = np.maximum(strike - s, 0.0) / strike
    cols = [np.ones_like(x), x, y, z, x * x, y * y, z * z, x * y, x * z, y * z, x ** 3, y ** 3, z ** 3, p, p * p, p ** 3]
    return np.stack(cols, axis=1)


def price_plain_lsmc(
    s: np.ndarray, v: np.ndarray, w: np.ndarray, strike: float, p: GDMRParams, maturity: float,
) -> dict[str, float]:
    """Price a Bermudan put by plain LSMC from simulated exercise-date states.

    s, v, w: arrays (n_paths, M+1) with the states at t_0..t_M (t_M = maturity, M exercise dates after t_0).
    Backward induction (Longstaff-Schwartz, in-sample OLS on all paths): the response is the discounted realized
    value of the next date, a path stops where the payoff exceeds the fitted continuation. The price is the
    mean discounted cashflow under the estimated stopping rule (no exercise at t_0).
    Returns {'price', 'se'} with se = std / sqrt(N).
    """
    n_paths, n_dates = s.shape
    m = n_dates - 1
    if m < 1:
        raise ValueError("at least one exercise date after t_0 is required")
    disc = np.exp(-p.r * maturity / m)
    cash = np.maximum(strike - s[:, m], 0.0)  # realized value at t_M, valued at t_n below
    for n in range(m - 1, 0, -1):
        y_resp = disc * cash
        design = plain_basis(s[:, n], v[:, n], w[:, n], strike, p.s0, p.theta)
        coef = np.linalg.lstsq(design, y_resp, rcond=None)[0]
        continuation = design @ coef
        payoff = np.maximum(strike - s[:, n], 0.0)
        cash = np.where(payoff > continuation, payoff, y_resp)
    disc_cash = disc * cash  # value at t_0
    price = float(disc_cash.mean())
    se = float(disc_cash.std(ddof=1) / np.sqrt(n_paths))
    return {"price": price, "se": se}
