#!/usr/bin/env bash
# Runs the tests and every experiment; results are written to results/.
# Append --full to an experiment command to use the paper values for every reduced count.
set -e
python -m pytest
python -m exp.exp1_reference_prices
python -m exp.exp2_step_sweep
python -m exp.exp3_path_sweep
python -m exp.exp5_heston_european
python -m exp.exp6_heston_bermudan
# Timing experiment last, on an otherwise idle machine.
python -m exp.exp4_efficiency_delta
