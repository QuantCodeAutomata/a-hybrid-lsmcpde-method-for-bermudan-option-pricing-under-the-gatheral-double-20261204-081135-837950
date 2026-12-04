# Guide for coding agents

Implements Kalicanin Dimitrov & Ni, "A Hybrid LSMC–PDE Method for Bermudan Option Pricing under the Gatheral
Double Mean-Reverting Model" (arXiv:2606.11237): hybrid LSMC–PDE vs plain LSMC for Bermudan puts under GDMR and
its Heston specialization.

## Layout
- `src/` flat library modules; parameters only in `src/config.py` (`*_PAPER` = paper value, `*_RUN` = executed value).
- `data/generate_synthetic.py` – the only path generator (no market data is used, so no API keys are needed).
- `exp/exp1..exp6_*.py` – experiments, run as `python -m exp.<name>` from the repository root; `--full` selects paper values.
- `tests/` – pytest; `results/` – aggregate CSV tables and PNG figures plus `RESULTS.md`.

## Commands
- Setup: `pip install -r requirements.txt`
- Tests: `python -m pytest` (equivalently `python -m pytest -m "not market_data"`; no test uses market data)
- Everything: `./reproduce.sh` (exp4 is a timing study; run it alone on an idle machine)

## Conventions
- Only aggregate tables and static PNG figures go to `results/`.
- Experiment commands overwrite the files in `results/`; after a rerun, check the numbers and verdicts in
  `results/RESULTS.md` against the new files and update them by hand.
- Any market-data keys would go only in an uncommitted `.env`.
