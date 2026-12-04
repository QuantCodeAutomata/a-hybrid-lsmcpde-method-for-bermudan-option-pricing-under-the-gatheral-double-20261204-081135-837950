"""Experiment 5: European puts under Heston, conditional MC (Corollary 3.2) vs plain MC (Section 6.1, Table 3)."""

import argparse
import time

import numpy as np
import pandas as pd

from data.generate_synthetic import simulate_gdmr
from src import config
from src.european import conditional_mc_put, lewis_put_price, plain_mc_put
from src.metrics import aggregate_rmse, rmse
from src.model import heston_params
from src.reporting import save_table


def heston_eu_params():
    """Heston specialization of the GDMR model with the Section 6.1 parameters."""
    return heston_params(config.S0, config.HESTON_EU_V0, config.HESTON_EU_KAPPA, config.HESTON_EU_THETA,
                         config.HESTON_EU_XI, config.HESTON_EU_RHO, config.HESTON_EU_R)


def simulate_m0_b0(p, maturity: float, steps_per_year: int, n_paths: int, rng: np.random.Generator):
    """Simulate the variance paths over [0, T] and return (m_0, B_0) per path (Section 3.4)."""
    steps = int(round(steps_per_year * maturity))
    sim = simulate_gdmr(p, maturity, 1, steps, n_paths, rng, with_asset=False)
    return np.log(p.s0) + sim["Z"][:, 0] + sim["I"][:, 0], sim["B"][:, 0]


def run_once(p, n_paths: int, steps_per_year: int, rng: np.random.Generator, refs: dict) -> dict:
    """One independent run: prices of all 15 contracts with both estimators on shared variance paths."""
    out = {}
    for t in config.HESTON_EU_MATURITIES:
        m0, b0 = simulate_m0_b0(p, t, steps_per_year, n_paths, rng)
        for k in config.HESTON_EU_STRIKES:
            xi = rng.standard_normal(n_paths)
            out[(k, t)] = (plain_mc_put(m0, b0, k, p.r, t, xi), conditional_mc_put(m0, b0, k, p.r, t))
    return out


def timing(p, runs: int, seed: int) -> dict[str, float]:
    """Runtime (s) for N=40,000, T=1, 48 steps/year, five strikes, averaged over runs (Section 6.1)."""
    plain, cond = [], []
    for r in range(runs):
        rng = np.random.default_rng([seed, 999, r])
        t0 = time.perf_counter()
        m0, b0 = simulate_m0_b0(p, 1.0, config.EXP5_TIMING_STEPS_PER_YEAR, config.EXP5_TIMING_PATHS, rng)
        for k in config.HESTON_EU_STRIKES:
            plain_mc_put(m0, b0, k, p.r, 1.0, rng.standard_normal(config.EXP5_TIMING_PATHS))
        plain.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        m0, b0 = simulate_m0_b0(p, 1.0, config.EXP5_TIMING_STEPS_PER_YEAR, config.EXP5_TIMING_PATHS, rng)
        for k in config.HESTON_EU_STRIKES:
            conditional_mc_put(m0, b0, k, p.r, 1.0)
        cond.append(time.perf_counter() - t0)
    return {"plain_mean_s": float(np.mean(plain)), "cond_mean_s": float(np.mean(cond)),
            "increase_pct": 100 * (np.mean(cond) / np.mean(plain) - 1)}


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    p = heston_eu_params()
    refs = {(k, t): lewis_put_price(k, t, p) for t in config.HESTON_EU_MATURITIES for k in config.HESTON_EU_STRIKES}
    save_table(pd.DataFrame([{"K": k, "T": t, "lewis_price": v} for (k, t), v in refs.items()]), "exp5_lewis_reference")
    n_runs = config.EXP5_RUNS_RUN
    contract_rows, agg_rows = [], []
    for si, spy in enumerate(config.EXP5_STEPS_PER_YEAR):
        for ni, n_paths in enumerate(config.EXP5_PATHS):
            runs = [run_once(p, n_paths, spy, np.random.default_rng([config.EXP5_SEED, si, ni, r]), refs) for r in range(n_runs)]
            r_plain, r_cond = [], []
            for c, ref in refs.items():
                est = np.array([run[c] for run in runs])
                rp, rc = rmse(est[:, 0], ref), rmse(est[:, 1], ref)
                r_plain.append(rp)
                r_cond.append(rc)
                contract_rows.append({"steps_per_year": spy, "N": n_paths, "K": c[0], "T": c[1], "ref": ref,
                                      "rmse_plain": rp, "rmse_cond": rc})
            ap, ac = aggregate_rmse(np.array(r_plain)), aggregate_rmse(np.array(r_cond))
            agg_rows.append({"steps_per_year": spy, "N": n_paths, "rmse_plain": ap, "rmse_cond": ac, "ratio": ap / ac})
            print(agg_rows[-1], flush=True)
    contracts = pd.DataFrame(contract_rows)
    save_table(contracts, "exp5_per_contract_rmse")
    agg = pd.DataFrame(agg_rows)
    save_table(agg, "exp5_aggregate_rmse")
    wins = int((contracts["rmse_cond"] < contracts["rmse_plain"]).sum())
    tm = timing(p, config.EXP5_TIMING_RUNS_RUN, config.EXP5_SEED)
    tm.update({"cond_wins_per_contract": wins, "n_contract_configs": len(contracts),
               "cond_wins_aggregate": int((agg["rmse_cond"] < agg["rmse_plain"]).sum())})
    save_table(pd.DataFrame([tm]), "exp5_timing_and_wins")
    print(tm)


if __name__ == "__main__":
    main()
