"""Output helpers: aggregate tables and static figures in results/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
METHOD_STYLE = {"plain": ("Plain LSMC", "tab:red", "o"), "hybrid": ("Hybrid LSMC-PDE", "tab:blue", "s")}


def save_table(df: pd.DataFrame, name: str) -> Path:
    """Write an aggregate table to results/<name>.csv."""
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / f"{name}.csv"
    df.to_csv(path, index=False)
    return path


def plot_relative_errors(df: pd.DataFrame, x_col: str, x_label: str, title: str, name: str, log_x: bool = False) -> Path:
    """One panel per strike: relative error (%) of both methods against x_col with CI-based error bars."""
    strikes = sorted(df["K"].unique())
    fig, axes = plt.subplots(1, len(strikes), figsize=(4 * len(strikes), 3.8), sharey=False)
    for ax, k in zip(axes, strikes):
        for method, (label, color, marker) in METHOD_STYLE.items():
            sub = df[(df["K"] == k) & (df["method"] == method)].sort_values(x_col)
            rel = 100 * sub["rel_error"].to_numpy()
            lo, hi = 100 * sub["eps_lower"].to_numpy(), 100 * sub["eps_upper"].to_numpy()
            ax.errorbar(sub[x_col], rel, yerr=[(rel - lo).clip(min=0), (hi - rel).clip(min=0)], color=color,
                        marker=marker, capsize=3, label=label, alpha=0.85)
        ax.set_title(f"K = {k:g}")
        ax.set_xlabel(x_label)
        ax.set_ylabel("relative error (%)")
        if log_x:
            ax.set_xscale("log")
        ax.grid(alpha=0.3)
    axes[0].legend()
    fig.suptitle(title)
    fig.tight_layout()
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / f"{name}.png"
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path
