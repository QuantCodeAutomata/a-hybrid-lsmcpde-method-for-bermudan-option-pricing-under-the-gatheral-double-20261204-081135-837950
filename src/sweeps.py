"""Shared single-configuration pricing runs used by the experiment scripts."""

import numpy as np
import pandas as pd

from data.generate_synthetic import simulate_gdmr
from src import config
from src.hybrid_lsmc import hybrid_price
from src.metrics import error_bars, relative_error
from src.model import gdmr_params, heston_params
from src.plain_lsmc import price_plain_lsmc


def price_gdmr_strikes(method: str, n_paths: int, n_steps: int, strikes: list[float], seed: list[int]) -> dict[float, dict[str, float]]:
    """Price Bermudan puts under the GDMR model (Table 1 parameters) from one fresh simulation.

    method: 'hybrid' (Hybrid LSMC-PDE) or 'plain' (plain LSMC); n_steps Euler steps over T with
    12 equally spaced exercise dates; all strikes reuse the same simulated paths.
    Returns {strike: {'price', 'se'}}.
    """
    if n_steps % config.N_EXERCISE:
        raise ValueError("n_steps must be a multiple of the number of exercise dates")
    p = gdmr_params()
    rng = np.random.default_rng(seed)
    substeps = n_steps // config.N_EXERCISE
    if method == "plain":
        sim = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, substeps, n_paths, rng, with_asset=True)
        return {k: price_plain_lsmc(sim["S"], sim["v"], sim["w"], k, p, config.MATURITY) for k in strikes}
    if method == "hybrid":
        sim = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, substeps, n_paths, rng, with_asset=False)
        out = {k: hybrid_price(sim, p, k, config.MATURITY) for k in strikes}
        return {k: {"price": o["price"], "se": o["se"]} for k, o in out.items()}
    raise ValueError(f"unknown method {method!r}")


def sweep_gdmr(paths_list: list[int], steps_list: list[int], seed: int) -> pd.DataFrame:
    """Accuracy sweep over (N, L, K, method) against the fixed reference prices (Eq. (16)).

    Rows: method, N, L, K, price, se, rel_error, eps_lower, eps_upper.
    """
    rows = []
    for ni, n_paths in enumerate(paths_list):
        for li, n_steps in enumerate(steps_list):
            for mi, method in enumerate(["plain", "hybrid"]):
                res = price_gdmr_strikes(method, n_paths, n_steps, config.STRIKES, [seed, ni, li, mi])
                for k, r in res.items():
                    ref = config.REFERENCE_PRICES[k]
                    lo, hi = error_bars(r["price"], r["se"], ref)
                    rows.append({"method": method, "N": n_paths, "L": n_steps, "K": k, "price": r["price"],
                                 "se": r["se"], "rel_error": relative_error(r["price"], ref),
                                 "eps_lower": lo, "eps_upper": hi})
                print(f"N={n_paths} L={n_steps} {method} done", flush=True)
    return pd.DataFrame(rows)


def price_heston_bermudan(method: str, n_paths: int, s0: float, n_exercise: int, seed: list[int]) -> float:
    """Price one Bermudan put under the Heston specialization (Section 6.2); returns the time-zero continuation value."""
    p = heston_params(s0, config.HESTON_BM_V0, config.HESTON_BM_KAPPA, config.HESTON_BM_THETA,
                      config.HESTON_BM_XI, config.HESTON_BM_RHO, config.HESTON_BM_R)
    rng = np.random.default_rng(seed)
    substeps = config.HESTON_BM_STEPS // n_exercise
    t, k = config.HESTON_BM_T, config.HESTON_BM_K
    if method == "plain":
        sim = simulate_gdmr(p, t, n_exercise, substeps, n_paths, rng, with_asset=True)
        return price_plain_lsmc(sim["S"], sim["v"], sim["w"], k, p, t)["price"]
    if method == "hybrid":
        sim = simulate_gdmr(p, t, n_exercise, substeps, n_paths, rng, with_asset=False)
        return hybrid_price(sim, p, k, t, rank_safe=True, report_continuation=True)["price"]
    raise ValueError(f"unknown method {method!r}")
