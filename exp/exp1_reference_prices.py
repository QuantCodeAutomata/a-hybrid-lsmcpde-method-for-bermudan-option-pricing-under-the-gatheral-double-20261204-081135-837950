"""Experiment 1: high-budget plain LSMC reference prices for 1-year Bermudan puts (Table 2)."""

import argparse
import resource
import time

import numpy as np
import pandas as pd

from data.generate_synthetic import simulate_gdmr
from src import config
from src.model import gdmr_params
from src.plain_lsmc import price_plain_lsmc
from src.reporting import save_table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="use the paper configuration")
    args = parser.parse_args()
    n_paths = config.REF_PATHS_PAPER if args.full else config.REF_PATHS_RUN
    p = gdmr_params()
    rng = np.random.default_rng(config.REF_SEED)
    start = time.perf_counter()
    sim = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, config.REF_STEPS // config.N_EXERCISE, n_paths,
                        rng, with_asset=True, batch=config.REF_BATCH)
    print(f"simulated {n_paths} paths x {config.REF_STEPS} steps in {time.perf_counter() - start:.1f}s", flush=True)
    rows = []
    for k in config.STRIKES:
        res = price_plain_lsmc(sim["S"], sim["v"], sim["w"], k, p, config.MATURITY)
        ref = config.REFERENCE_PRICES[k]
        rows.append({"K": k, "price": res["price"], "se": res["se"],
                     "ci_low": res["price"] - 1.96 * res["se"], "ci_high": res["price"] + 1.96 * res["se"],
                     "paper_price": ref, "diff": res["price"] - ref, "diff_in_se": (res["price"] - ref) / res["se"]})
        print(rows[-1], flush=True)
    save_table(pd.DataFrame(rows), "exp1_reference_prices")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"total {time.perf_counter() - start:.1f}s, peak memory {peak:.0f} MiB")


if __name__ == "__main__":
    main()
