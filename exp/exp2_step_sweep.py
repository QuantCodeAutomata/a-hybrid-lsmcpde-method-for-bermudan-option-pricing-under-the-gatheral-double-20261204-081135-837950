"""Experiment 2: accuracy vs number of Euler steps at fixed path budgets (Section 5.2, Figures 1-2)."""

import pandas as pd

from src import config
from src.reporting import plot_relative_errors, save_table
from src.sweeps import sweep_gdmr


def main() -> None:
    df = sweep_gdmr(config.EXP2_PATHS, config.EXP2_STEPS, config.EXP2_SEED)
    save_table(df, "exp2_step_sweep")
    summary = df.groupby(["N", "method"])["rel_error"].agg(["min", "max", "mean"]).reset_index()
    wins = df.pivot_table(index=["N", "L", "K"], columns="method", values="rel_error")
    summary["hybrid_win_share"] = summary["N"].map((wins["hybrid"] < wins["plain"]).groupby("N").mean())
    save_table(summary, "exp2_summary")
    print(summary.to_string())
    for n_paths in config.EXP2_PATHS:
        sub = df[df["N"] == n_paths]
        plot_relative_errors(sub, "L", "Euler steps", f"Relative errors, N = {n_paths}", f"exp2_rel_errors_N{n_paths}")


if __name__ == "__main__":
    main()
