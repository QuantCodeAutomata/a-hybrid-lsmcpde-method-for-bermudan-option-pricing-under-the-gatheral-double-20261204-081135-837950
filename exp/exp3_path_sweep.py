"""Experiment 3: accuracy vs number of paths at fixed Euler steps (Section 5.3, Figures 3-4)."""

import pandas as pd

from src import config
from src.reporting import plot_relative_errors, save_table
from src.sweeps import sweep_gdmr


def main() -> None:
    frames = []
    for li, steps in enumerate(config.EXP3_STEPS):
        df = sweep_gdmr(config.EXP3_PATHS, [steps], config.EXP3_SEED + li)
        frames.append(df)
        plot_relative_errors(df, "N", "number of paths", f"Relative errors, L = {steps} Euler steps",
                             f"exp3_rel_errors_L{steps}", log_x=True)
    full = pd.concat(frames, ignore_index=True)
    save_table(full, "exp3_path_sweep")
    atm = full[full["K"] == 100.0].groupby(["L", "method"])["rel_error"].agg(["min", "max"]).reset_index()
    save_table(atm, "exp3_summary_K100")
    print(atm.to_string())


if __name__ == "__main__":
    main()
