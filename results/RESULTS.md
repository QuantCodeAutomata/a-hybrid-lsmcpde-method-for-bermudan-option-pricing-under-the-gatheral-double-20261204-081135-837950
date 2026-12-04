# Results

Paper: *A Hybrid LSMC–PDE Method for Bermudan Option Pricing under the Gatheral Double Mean-Reverting (GDMR) Model*,
Kalicanin Dimitrov and Ni (arXiv:2606.11237). All experiments use simulated data from the GDMR model
(Table 1 parameters) or its Heston specialization. Every number below is taken from the files in this folder
written by the final run of each experiment.

Verdict rule: *reproduced* if the value is within 10% of the paper's value (same sign) and the paper's qualitative
statement holds; *not reproduced* if it differs by more than 50% or the qualitative statement fails; otherwise
*partially reproduced*. Executed configuration: the paper's configuration for exp. 1, 2, 3, 5, 6 and for the
single-option timing of exp. 4; the multi-strike timing of exp. 4 uses 4 runs instead of 20 (see Deviations).

## Experiment 1 – High-budget plain LSMC reference prices (Table 2)

1,200,000 paths, 1200 Euler steps, 12 exercise dates, 16-term basis (`exp1_reference_prices.csv`).

| K | price | SE | paper price | diff / SE | verdict |
|---|---|---|---|---|---|
| 70 | 2.53970 | 0.00712 | 2.522851 | 2.37 | reproduced (0.7% difference) |
| 80 | 4.31747 | 0.00940 | 4.298933 | 1.97 | reproduced (0.4%) |
| 90 | 6.95079 | 0.01181 | 6.942119 | 0.73 | reproduced (0.1%) |
| 100 | 10.68929 | 0.01412 | 10.682037 | 0.51 | reproduced (0.07%) |
| 110 | 15.75266 | 0.01582 | 15.743520 | 0.58 | reproduced (0.06%) |

Prices increase in K and SEs increase with K, as in the paper. For K = 70 and 80 the paper's price lies outside
our 95% interval (about 2 SE away); a single run per strike is used on both sides. The cause was not isolated. The paper's values are used as the fixed references in exp. 2 and 3.

## Experiment 2 – Fixed path budgets, varying Euler steps (Section 5.2, Figures 1–2)

One run per configuration, N ∈ {20,000, 60,000}, L ∈ {24, 48, 72, 96}, five strikes; relative errors against the
paper's fixed references (`exp2_step_sweep.csv`, `exp2_summary.csv`, `exp2_rel_errors_N20000.png`,
`exp2_rel_errors_N60000.png`).

| N | method | rel. error range, ours (%) | paper range (%) | verdict (range) |
|---|---|---|---|---|
| 20,000 | plain | 0.020 – 7.47 | 0.344 – 8.645 | partially reproduced |
| 20,000 | hybrid | 0.0097 – 6.16 | 0.019 – 7.459 | partially reproduced |
| 60,000 | plain | 0.021 – 9.15 | 0.102 – 7.720 | partially reproduced |
| 60,000 | hybrid | 0.020 – 6.55 | 0.028 – 7.857 | partially reproduced |

Share of the 20 (L, K) configurations in which the hybrid error is smaller: 55% at N = 20,000, 60% at N = 60,000;
mean relative error (plain / hybrid): 2.52% / 1.86% at 20,000 and 1.87% / 1.63% at 60,000. The paper's
qualitative statement (the hybrid is smaller in most but not all configurations) holds in direction; the
margin is modest. Verdict on the qualitative claim: partially reproduced.

## Experiment 3 – Fixed Euler steps, varying path budgets (Section 5.3, Figures 3–4)

One run per configuration, L ∈ {48, 60}, N ∈ {250, …, 60,000}, five strikes (`exp3_path_sweep.csv`,
`exp3_summary_K100.csv`, `exp3_rel_errors_L48.png`, `exp3_rel_errors_L60.png`).

K = 100 relative error ranges (%):

| L | method | ours | paper | verdict |
|---|---|---|---|---|
| 48 | plain | 0.44 – 18.64 | 1.105 – 25.948 | partially reproduced |
| 48 | hybrid | 0.76 – 6.90 | 0.088 – 11.118 | partially reproduced |
| 60 | plain | 0.83 – 9.79 | 1.324 – 28.932 | partially reproduced |
| 60 | hybrid | 0.49 – 14.73 | 0.049 – 10.102 | partially reproduced |

The hybrid error is smaller than the plain error in 51% of all (L, N, K) cases (90% at N = 1000, 80% at
N = 5000, 50% at N = 250 and 10,000, 10% at 20,000, 60% at 40,000, 20% at 60,000). The paper's claim that the
reduction is clearest at low and moderate path counts holds at N = 1000 and 5000, but not at N = 250 for
K = 100 and L = 60 (hybrid 14.7% vs plain 7.8%), and the large plain-LSMC errors (about 26–29%) of the paper at
250 paths are not reached (at most 18.6% for K = 100). With one run per cell, differences between single
estimates are dominated by sampling noise; the claim of a systematic reduction is partially reproduced.

## Experiment 4 – Computational efficiency and Delta curves (Section 5.5, Figures 5–6)

Timing (`exp4_timing_single.csv`, `exp4_timing_multi.csv`, `exp4_runtime.png`), 60,000 paths, 96 steps, N_S = 301:

| quantity | ours | paper | verdict |
|---|---|---|---|
| single option, plain (s, mean ± std, 20 runs) | 0.814 ± 0.044 | 0.665 ± 0.074 | partially reproduced (+22%) |
| single option, hybrid (s) | 22.98 ± 0.55 | 41.492 ± 4.550 | partially reproduced (−45%) |
| 10 points, plain (s) | 3.54 | 3.5 | reproduced |
| 50 points, plain (s) | 16.08 | 14.0 | partially reproduced (+15%) |
| 100 points, plain (s) | 31.88 | 27.1 | partially reproduced (+18%) |
| 301 points, plain (s) | 94.28 | 79.3 | partially reproduced (+19%) |
| 512 points, plain (s) | 161.57 | 135.2 | partially reproduced (+20%) |
| hybrid, all point counts (s) | 22.98 | 41.5 | partially reproduced (−45%) |

Plain-LSMC time grows linearly in the number of points and the hybrid time is constant, as in the paper; the
single-option plain method is much faster than the hybrid. The paper's crossover lies between 100 and 301
points; ours lies between 50 and 100 points (hybrid 22.98 s against plain 16.08 s at 50 and 31.88 s at 100), so the
crossover location is not reproduced. Timings are hardware- and library-dependent (different machine, SciPy FFT in
place of the paper's implementation); the cause of the difference in the hybrid/plain cost ratio was not isolated.

Delta curves over 512 initial prices in [60, 160], K_0 = 100 (`exp4_delta_regularity.csv`,
`exp4_price_delta_curves.png`): both Deltas run from −1 at low S to about −0.04 (plain) / −0.045 (hybrid) at high S,
matching the paper's shape. Largest price difference between the two curves: 0.078. Irregularity of the finite-difference Delta
(plain / hybrid): total variation 5.35 / 0.98; RMS second difference 0.0221 / 0.0014; sign changes of the Delta increments
298 / 55; share of non-monotone increments 46.4% / 7.0%. The paper's qualitative result (plain Delta oscillates
noticeably, hybrid Delta is much smoother; price curves visually similar) is reproduced.

## Experiment 5 – European puts under Heston: conditional MC vs plain MC (Section 6.1, Table 3)

Lewis reference prices (`exp5_lewis_reference.csv`) match the paper's Table C1 values to the printed digits:
(T=1, K=100) 5.547076; (T=1/12, K=100) 1.770094; (T=2, K=100) 7.283099; (T=1, K=80) 0.525339 – reproduced.

Aggregate RMSE over 15 contracts and 15 runs (`exp5_aggregate_rmse.csv`); the 15-run RMSE itself has a sampling error
of several percent, so differences of up to about 10% are within its noise:

| steps/yr | N | plain (ours / paper) | verdict | conditional (ours / paper) | verdict | ratio (ours / paper) |
|---|---|---|---|---|---|---|
| 24 | 10000 | 0.08383 / 0.07578 | partially reproduced | 0.02085 / 0.02713 | partially reproduced | 4.02 / 2.79 |
| 24 | 20000 | 0.05767 / 0.05846 | reproduced | 0.01871 / 0.01809 | reproduced | 3.08 / 3.23 |
| 24 | 40000 | 0.04405 / 0.04666 | reproduced | 0.01331 / 0.01298 | reproduced | 3.31 / 3.59 |
| 24 | 80000 | 0.03056 / 0.03736 | partially reproduced | 0.00894 / 0.01073 | partially reproduced | 3.42 / 3.48 |
| 48 | 10000 | 0.07707 / 0.10661 | partially reproduced | 0.02670 / 0.02314 | partially reproduced | 2.89 / 4.61 |
| 48 | 20000 | 0.05897 / 0.05312 | partially reproduced | 0.01672 / 0.01667 | reproduced | 3.53 / 3.19 |
| 48 | 40000 | 0.04446 / 0.04134 | reproduced | 0.01357 / 0.01255 | reproduced | 3.28 / 3.29 |
| 48 | 80000 | 0.03611 / 0.02594 | partially reproduced | 0.00968 / 0.00717 | partially reproduced | 3.73 / 3.62 |
| 96 | 10000 | 0.08623 / 0.07226 | partially reproduced | 0.02202 / 0.02322 | reproduced | 3.92 / 3.11 |
| 96 | 20000 | 0.05702 / 0.06457 | partially reproduced | 0.01697 / 0.01509 | partially reproduced | 3.36 / 4.28 |
| 96 | 40000 | 0.04188 / 0.04232 | reproduced | 0.01025 / 0.01278 | partially reproduced | 4.09 / 3.31 |
| 96 | 80000 | 0.03011 / 0.03450 | partially reproduced | 0.00670 / 0.00731 | reproduced | 4.49 / 4.72 |

Qualitative results: the conditional estimator has the lower aggregate RMSE in 12 of 12 configurations (ratios
2.89–4.49 against the paper's 2.8–4.7) – reproduced; it has the lower per-contract RMSE in 176 of 180 configurations
against the paper's 178 of 180 (`exp5_timing_and_wins.csv`) – reproduced (within two cases). RMSE decreases monotonically with N for
both estimators at each step count, as in the paper.

Timing (N = 40,000, T = 1, 48 steps/yr, five strikes, 20 runs): plain 0.0909 s, conditional 0.0932 s (+2.5%), against
0.3312 s and 0.3629 s (+9.6%) in the paper. Absolute times are hardware-dependent (vectorised NumPy on a different
machine); the conditional estimator is slightly slower than plain MC in both – the sign of the difference is
reproduced, the magnitude (+2.5% against +9.6%) is partially reproduced; the absolute times are not comparable.

## Experiment 6 – Bermudan puts under Heston: hybrid vs plain LSMC against COS prices (Section 6.2, Table 4)

Nine contracts, 10 runs per method, 120 Euler steps (`exp6_aggregate_rmse.csv`, `exp6_per_contract.csv`):

| N | plain (ours / paper) | verdict | hybrid (ours / paper) | verdict | ratio (ours / paper) | hybrid wins |
|---|---|---|---|---|---|---|
| 5000 | 0.07481 / 0.07422 | reproduced | 0.03330 / 0.02599 | partially reproduced | 2.25 / 2.86 | 9 of 9 |
| 10000 | 0.03867 / 0.05128 | partially reproduced | 0.02399 / 0.01945 | partially reproduced | 1.61 / 2.64 | 9 of 9 |
| 20000 | 0.03026 / 0.02829 | reproduced | 0.02001 / 0.01558 | partially reproduced | 1.51 / 1.82 | 9 of 9 |

The hybrid method has the lower RMSE for all nine contracts at every path count (27 of 27, as in the paper) and the
lower aggregate RMSE at every path count – reproduced. At 20,000 paths the per-contract hybrid RMSE ranges
0.0125–0.0281 (paper 0.00879–0.02202) and plain 0.0191–0.0432 (paper 0.01940–0.03697) – partially reproduced.
Our hybrid aggregate RMSE is 28%, 23% and 28% above the paper's at the three path counts. The mean hybrid price
errors against COS at 20,000 paths are small (0.0035 to 0.012 in absolute value) relative to the RMSE, so the
excess is mainly sampling noise rather than bias; the cause of the larger hybrid noise was not identified.

## Deviations from the paper

- **Data**: no market data is used; all data are simulated, as in the paper. COS reference prices are the values
  published in the paper (Table D1); no COS implementation is included.
- **Unspecified details (assumptions)**: exercise dates are equally spaced, t_n = n/12; plain LSMC simulates the asset by
  log-Euler with the correlated 3D increments and its price is the stopping-time cash-flow mean with SE = std/√N;
  the truncation level R of Eq. (13) is not specified and is set to 1e12 (spectral norm of A^{-1}), so the truncation does not bind
  in the experiments; the 99.9% volatility-quantile bounds are empirical quantiles over all paths and exercise dates;
  hybrid and plain estimators use independent random draws; one run per configuration in exp. 2 and 3 (the paper does not state the number of repetitions).
- **Rank-deficient regressions (exp. 6)**: with v' constant, the hybrid 10-term and plain 16-term bases are rank-deficient;
  a Moore–Penrose pseudo-inverse with relative cut-off 1e-10 is used (the paper does not state its handling).
- **Exp. 4 multi-strike timing**: 4 runs per point count instead of the paper's 20, because the plain-LSMC total for 512
  points takes about 160 s per run; the full count is selected with `python -m exp.exp4_efficiency_delta --full`
  (estimated about 1 hour 40 minutes on this machine). The single-option timing uses the paper's 20 runs.
  The hybrid time reported for every point count is the single-option mean, as in the paper.
- **Exp. 4 Delta**: central finite differences on the 512-point curves (the paper does not specify the scheme).
- **Timings**: absolute times differ from the paper's because the hardware and FFT library differ; the hybrid single-option time
  (22.98 s) is 45% below the paper's 41.49 s and the plain time 22% above its 0.665 s. The cause of the changed cost ratio was not isolated.
- **Exp. 1**: K = 70 and 80 prices differ from the paper's by about 2 SE (single runs on both sides); no further cause was identified.
- **Exp. 6**: the hybrid RMSE is about 25–30% higher than in the paper; the cause was not identified.

## Not reproduced

- Tables B1–B4 (the per-configuration price estimates behind Figures 1–4) are not reproduced one-to-one; only the relative-error
  summaries derived from the same sweeps are compared, since single-run estimates differ from the paper's random draws.
- The crossover of the multi-strike timing between 100 and 301 points (exp. 4) is not reproduced (see exp. 4).
