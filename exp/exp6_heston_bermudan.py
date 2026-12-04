"""Experiment 6: Bermudan puts under Heston, Hybrid LSMC-PDE vs plain LSMC against COS prices (Section 6.2, Table 4)."""

import argparse
from multiprocessing import Pool

import numpy as np
import pandas as pd

from src import config
from src.metrics import aggregate_rmse, rmse
from src.reporting import save_table
from src.sweeps import price_heston_bermudan

WORKERS = 3  # parallel processes (implementation setting)


def _task(args: tuple) -> tuple:
    method, n_paths, s0, m, run, seed_idx = args
    price = price_heston_bermudan(method, n_paths, s0, m, [config.EXP6_SEED, seed_idx, run])
    return method, n_paths, s0, m, run, price


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    tasks = []
    for ni, n_paths in enumerate(config.EXP6_PATHS):
        for s0 in config.HESTON_BM_S0:
            for m in config.HESTON_BM_M:
                for run in range(config.EXP6_RUNS_RUN):
                    for mi, method in enumerate(["plain", "hybrid"]):
                        tasks.append((method, n_paths, s0, m, run, ni * 2 + mi))
    tasks.sort(key=lambda t: -(t[1] * t[3]))  # longest jobs first
    with Pool(WORKERS) as pool:
        res = []
        for i, r in enumerate(pool.imap_unordered(_task, tasks, chunksize=1)):
            res.append(r)
            if i % 100 == 0:
                print(f"{i}/{len(tasks)}", flush=True)
    raw = pd.DataFrame(res, columns=["method", "N", "S0", "M", "run", "price"])
    rows = []
    for (method, n_paths, s0, m), g in raw.groupby(["method", "N", "S0", "M"]):
        ref = config.HESTON_BM_COS[(m, s0)]
        rows.append({"method": method, "N": n_paths, "S0": s0, "M": m, "mean_price": g["price"].mean(),
                     "cos_price": ref, "rmse": rmse(g["price"].to_numpy(), ref)})
    contracts = pd.DataFrame(rows)
    save_table(contracts, "exp6_per_contract")
    agg_rows = []
    for n_paths, g in contracts.groupby("N"):
        a = {meth: aggregate_rmse(g[g["method"] == meth]["rmse"].to_numpy()) for meth in ["plain", "hybrid"]}
        pivot = g.pivot_table(index=["S0", "M"], columns="method", values="rmse")
        agg_rows.append({"N": n_paths, "rmse_plain": a["plain"], "rmse_hybrid": a["hybrid"],
                         "ratio": a["plain"] / a["hybrid"], "hybrid_wins": int((pivot["hybrid"] < pivot["plain"]).sum()),
                         "n_contracts": len(pivot), "hybrid_rmse_min": pivot["hybrid"].min(),
                         "hybrid_rmse_max": pivot["hybrid"].max(), "plain_rmse_min": pivot["plain"].min(),
                         "plain_rmse_max": pivot["plain"].max()})
    agg = pd.DataFrame(agg_rows)
    save_table(agg, "exp6_aggregate_rmse")
    print(agg.to_string())


if __name__ == "__main__":
    main()
