# A Hybrid LSMC–PDE Method for Bermudan Option Pricing under the Gatheral Double Mean-Reverting Model

Paper: *A Hybrid LSMC–PDE Method for Bermudan Option Pricing under the Gatheral Double Mean-Reverting (GDMR) Model*,
Kalicanin Dimitrov and Ni (arXiv:2606.11237).

This repository implements the Hybrid LSMC–PDE estimator (Section 4, Algorithm 1), plain Longstaff–Schwartz LSMC,
the conditional Monte Carlo estimator for European puts (Corollary 3.2) and the Lewis semi-analytical Heston
reference (Appendix C.1), and reproduces the paper's numerical study (Sections 5 and 6). All data are simulated;
no market data or API keys are used.

## Layout

- `src/` – library: `config.py` (all parameters), `model.py` (GDMR parameters, Brownian projection, truncated Euler),
  `plain_lsmc.py`, `hybrid_lsmc.py`, `european.py` (Lewis, conditional and plain MC), `metrics.py`, `sweeps.py`, `reporting.py`.
- `data/generate_synthetic.py` – simulation of the GDMR/Heston paths used by every experiment.
- `exp/` – one script per experiment; `tests/` – pytest suite; `results/` – aggregate tables, figures and `RESULTS.md`.

## Usage

```
pip install -r requirements.txt
python -m pytest
python -m exp.exp1_reference_prices      # Table 2: high-budget plain LSMC reference prices
python -m exp.exp2_step_sweep            # Section 5.2, Figures 1-2
python -m exp.exp3_path_sweep            # Section 5.3, Figures 3-4
python -m exp.exp4_efficiency_delta      # Section 5.5, Figures 5-6 (run on an idle machine)
python -m exp.exp5_heston_european       # Section 6.1, Table 3
python -m exp.exp6_heston_bermudan       # Section 6.2, Table 4
./reproduce.sh                           # everything
```

`python -m exp.exp4_efficiency_delta --full` uses the paper's 20 runs for the multi-strike timing (default: 4).
Findings, deviations and verdicts are in `results/RESULTS.md`.
