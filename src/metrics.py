"""Accuracy metrics: relative errors with CI-based error bars (Eq. (16)) and RMSE."""

import numpy as np


def relative_error(price: float, reference: float) -> float:
    """eps_rel = |V_hat - V_ref| / |V_ref|, Eq. (16)."""
    return abs(price - reference) / abs(reference)


def error_bars(price: float, se: float, reference: float) -> tuple[float, float]:
    """(eps_lower, eps_upper): min/max of |V - V_ref|/|V_ref| over V in [price -/+ 1.96 se] (Section 5.1)."""
    left, right = price - 1.96 * se, price + 1.96 * se
    upper = max(abs(left - reference), abs(right - reference)) / abs(reference)
    lower = 0.0 if left <= reference <= right else min(abs(left - reference), abs(right - reference)) / abs(reference)
    return lower, upper


def rmse(estimates: np.ndarray, reference: float) -> float:
    """Root mean squared error of repeated estimates against a reference value."""
    est = np.asarray(estimates, dtype=float)
    return float(np.sqrt(np.mean((est - reference) ** 2)))


def aggregate_rmse(per_contract_rmse: np.ndarray) -> float:
    """RMSE_agg = sqrt(mean_c RMSE(c)^2) over contracts (Sections 6.1-6.2)."""
    r = np.asarray(per_contract_rmse, dtype=float)
    return float(np.sqrt(np.mean(r ** 2)))
