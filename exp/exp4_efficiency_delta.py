"""Experiment 4: single vs multi-strike runtime and Delta-curve regularity (Section 5.5, Figures 5-6)."""

import argparse
import time

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from data.generate_synthetic import simulate_gdmr  # noqa: E402
from src import config  # noqa: E402
from src.hybrid_lsmc import hybrid_price  # noqa: E402
from src.model import gdmr_params  # noqa: E402
from src.plain_lsmc import price_plain_lsmc  # noqa: E402
from src.reporting import RESULTS_DIR, save_table  # noqa: E402

SUBSTEPS = config.EXP4_STEPS // config.N_EXERCISE


def stock_grid(n_points: int) -> np.ndarray:
    """Equally spaced initial stock prices over the Section 5.5 range."""
    return np.linspace(config.EXP4_S_RANGE[0], config.EXP4_S_RANGE[1], n_points)


def plain_curve(sim: dict, s_values: np.ndarray, p) -> np.ndarray:
    """Plain LSMC price V(S, K_0) via homogeneity, Eq. (17): V(S, K_0) = (S/S_0) V(S_0, K_0 S_0 / S)."""
    strikes = p.s0 * config.EXP4_K0 / s_values
    prices = np.array([price_plain_lsmc(sim["S"], sim["v"], sim["w"], k, p, config.MATURITY)["price"] for k in strikes])
    immediate = np.maximum(strikes - p.s0, 0.0)
    return (s_values / p.s0) * np.maximum(prices, immediate)


def hybrid_curve(sim: dict, s_values: np.ndarray, p, n_s: int) -> np.ndarray:
    """Hybrid price V(S, K_0) on the asset grid, interpolated linearly in log-price (Section 5.5)."""
    out = hybrid_price(sim, p, config.EXP4_K0, config.MATURITY, n_s=n_s, return_curve=True)
    v = np.maximum(np.maximum(config.EXP4_K0 - out["grid_s"], 0.0), out["curve"])
    return np.interp(np.log(s_values), np.log(out["grid_s"]), v)


def timing_single(runs: int) -> pd.DataFrame:
    """Total time (simulation + backward induction + estimate) of one option, S_0 = K = 100."""
    p = gdmr_params()
    rows = []
    for method in ["plain", "hybrid"]:
        times = []
        for r in range(runs):
            rng = np.random.default_rng([config.EXP4_SEED, 1, r])
            t0 = time.perf_counter()
            if method == "plain":
                sim = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, SUBSTEPS, config.EXP4_PATHS, rng, True)
                price_plain_lsmc(sim["S"], sim["v"], sim["w"], 100.0, p, config.MATURITY)
            else:
                sim = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, SUBSTEPS, config.EXP4_PATHS, rng, False)
                hybrid_price(sim, p, 100.0, config.MATURITY)
            times.append(time.perf_counter() - t0)
        rows.append({"method": method, "runs": runs, "mean_s": np.mean(times), "std_s": np.std(times, ddof=1)})
        print(rows[-1], flush=True)
    return pd.DataFrame(rows)


def timing_multi(runs: int, hybrid_mean_s: float) -> pd.DataFrame:
    """Plain LSMC total time for m strikes on shared paths; hybrid time is independent of m (one backward induction)."""
    p = gdmr_params()
    rows = []
    for m in config.EXP4_MULTI_POINTS:
        times = []
        for r in range(runs):
            rng = np.random.default_rng([config.EXP4_SEED, 2, m, r])
            t0 = time.perf_counter()
            sim = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, SUBSTEPS, config.EXP4_PATHS, rng, True)
            plain_curve(sim, stock_grid(m), p)
            times.append(time.perf_counter() - t0)
        rows.append({"points": m, "runs": runs, "plain_mean_s": np.mean(times), "hybrid_mean_s": hybrid_mean_s})
        print(rows[-1], flush=True)
    return pd.DataFrame(rows)


def roughness(s_values: np.ndarray, price: np.ndarray) -> dict[str, float]:
    """Finite-difference Delta (central, no smoothing) and regularity measures of the Delta curve."""
    delta = np.gradient(price, s_values)
    d1 = np.diff(delta)
    return {"delta_min": delta.min(), "delta_max": delta.max(), "delta_total_variation": np.abs(d1).sum(),
            "delta_second_diff_rms": float(np.sqrt(np.mean(np.diff(delta, 2) ** 2))),
            "delta_increment_sign_changes": int((np.diff(np.sign(d1)) != 0).sum()),
            "delta_non_monotone_share": float((d1 < 0).mean())}


def delta_study() -> pd.DataFrame:
    """Price and Delta curves over 512 initial stock prices with K_0 = 100 (Figure 6)."""
    p = gdmr_params()
    s_values = stock_grid(config.EXP4_N_CURVE)
    rng = np.random.default_rng([config.EXP4_SEED, 3])
    sim_plain = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, SUBSTEPS, config.EXP4_PATHS, rng, True)
    t0 = time.perf_counter()
    price_plain = plain_curve(sim_plain, s_values, p)
    print(f"plain curve {time.perf_counter() - t0:.1f}s", flush=True)
    del sim_plain
    sim_hybrid = simulate_gdmr(p, config.MATURITY, config.N_EXERCISE, SUBSTEPS, config.EXP4_PATHS, rng, False)
    t0 = time.perf_counter()
    price_hybrid = hybrid_curve(sim_hybrid, s_values, p, config.EXP4_N_CURVE)
    print(f"hybrid curve {time.perf_counter() - t0:.1f}s", flush=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for name, price, color in [("Plain LSMC", price_plain, "tab:red"), ("Hybrid LSMC-PDE", price_hybrid, "tab:blue")]:
        axes[0].plot(s_values, price, color=color, label=name)
        axes[1].plot(s_values, np.gradient(price, s_values), color=color, label=name)
    axes[0].set(title="Bermudan put price, K_0 = 100", xlabel="initial stock price S_0", ylabel="price")
    axes[1].set(title="Delta (finite differences, no smoothing)", xlabel="initial stock price S_0", ylabel="Delta")
    for ax in axes:
        ax.legend()
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "exp4_price_delta_curves.png", dpi=130)
    plt.close(fig)
    rows = [{"method": n, "max_abs_price_diff_vs_other": float(np.abs(price_plain - price_hybrid).max()), **roughness(s_values, pr)}
            for n, pr in [("plain", price_plain), ("hybrid", price_hybrid)]]
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="use the paper number of runs for every timing")
    args = parser.parse_args()
    multi_runs = config.EXP4_MULTI_RUNS_PAPER if args.full else config.EXP4_MULTI_RUNS_RUN
    single_runs = config.EXP4_SINGLE_RUNS_PAPER if args.full else config.EXP4_SINGLE_RUNS_RUN
    RESULTS_DIR.mkdir(exist_ok=True)
    single = timing_single(single_runs)
    save_table(single, "exp4_timing_single")
    multi = timing_multi(multi_runs, float(single.loc[single["method"] == "hybrid", "mean_s"].iloc[0]))
    save_table(multi, "exp4_timing_multi")
    save_table(delta_study(), "exp4_delta_regularity")
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.plot(multi["points"], multi["plain_mean_s"], "o-", color="tab:red", label="Plain LSMC")
    ax.plot(multi["points"], multi["hybrid_mean_s"], "s-", color="tab:blue", label="Hybrid LSMC-PDE")
    ax.set(xlabel="number of evaluation points", ylabel="total time (s)", title="Runtime vs number of prices")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "exp4_runtime.png", dpi=130)


if __name__ == "__main__":
    main()
