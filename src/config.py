"""All experiment parameters as module-level variables.

Each variable carries its meaning, unit and source. `*_PAPER` is the value of the
paper; `*_RUN` is the value executed by default; `python -m exp.<name> --full`
selects the paper values.
"""

# ---------------------------------------------------------------- GDMR model (Table 1, Section 5.1)
S0 = 100.0  # initial asset price (Table 1)
V0 = 0.114  # initial variance v_0 (Table 1)
W0 = 0.110  # initial long-run variance v'_0 (Table 1)
RATE = 0.02  # risk-free rate r, per year (Table 1)
MATURITY = 1.0  # option maturity T, years (Table 1)
KAPPA1 = 5.5  # mean-reversion speed of v (Table 1)
KAPPA2 = 0.1  # mean-reversion speed of v' (Table 1)
THETA = 0.078  # long-run level of v' (Table 1)
XI1 = 2.689  # vol-of-vol of v (Table 1)
XI2 = 0.502  # vol-of-vol of v' (Table 1)
DELTA1 = 0.94  # CEV exponent of v (Table 1)
DELTA2 = 0.94  # CEV exponent of v' (Table 1)
RHO12 = -0.982  # correlation of dW1 and dW2 (Table 1)
RHO13 = -0.727  # correlation of dW1 and dW3 (Table 1)
RHO23 = 0.590  # correlation of dW2 and dW3 (Table 1)
STRIKES = [70.0, 80.0, 90.0, 100.0, 110.0]  # put strikes K (Section 5.1)
N_EXERCISE = 12  # Bermudan exercise dates after t_0, equally spaced t_n = nT/12 (Section 5.1; spacing assumed equal)

# ---------------------------------------------------------------- Hybrid LSMC-PDE numerics (Sections 4.3, 5.1)
N_S = 301  # number of log-price grid points (Section 5.1)
GRID_LOWER_FRACTION = 0.30  # y_min = log(0.30*S_0) (Section 5.1)
GRID_UPPER_FACTOR = 3.5  # y_max = log(3.5*max(S_0,K)) (Section 5.1)
VOL_QUANTILE = 0.999  # q_v: quantile defining v_max, w_max (Section 5.1)
TRUNCATION_R = 1e12  # R of the truncated inverse, Eq. (13); value not specified in the paper
FFT_WORKERS = 1  # threads used by scipy.fft (implementation setting)
HYBRID_CHUNK = 4000  # paths per FFT batch (memory setting, no effect on results)

# ---------------------------------------------------------------- Reference prices (Table 2)
REFERENCE_PRICES = {70.0: 2.522851, 80.0: 4.298933, 90.0: 6.942119, 100.0: 10.682037, 110.0: 15.743520}  # V_ref by strike (Table 2)
REF_PATHS_PAPER = 1_200_000  # exp 1 path count (Section 5.1)
REF_PATHS_RUN = 1_200_000  # executed path count (equal to the paper)
REF_STEPS = 1200  # exp 1 Euler steps (Section 5.1)
REF_BATCH = 50_000  # paths per simulation batch (memory setting)
REF_SEED = 20240101  # RNG seed (not specified in the paper)

# ---------------------------------------------------------------- Exp 2: step sweep (Section 5.2)
EXP2_PATHS = [20_000, 60_000]  # path budgets N (Section 5.2)
EXP2_STEPS = [24, 48, 72, 96]  # Euler steps L (Section 5.2)
EXP2_SEED = 20240202  # RNG seed (not specified in the paper)

# ---------------------------------------------------------------- Exp 3: path sweep (Section 5.3)
EXP3_PATHS = [250, 1000, 5000, 10_000, 20_000, 40_000, 60_000]  # path budgets N (Section 5.3)
EXP3_STEPS = [48, 60]  # Euler steps L (Section 5.3)
EXP3_SEED = 20240303  # RNG seed (not specified in the paper)

# ---------------------------------------------------------------- Exp 4: efficiency and Delta (Section 5.5)
EXP4_PATHS = 60_000  # paths (Section 5.5)
EXP4_STEPS = 96  # Euler steps (Section 5.5)
EXP4_K0 = 100.0  # reference strike K_0 (Section 5.5)
EXP4_S_RANGE = (60.0, 160.0)  # stock-price range of the curves (Section 5.5)
EXP4_N_CURVE = 512  # number of equally spaced initial stock prices (Section 5.5)
EXP4_MULTI_POINTS = [10, 50, 100, 301, 512]  # evaluation counts for the multi-strike timing (Section 5.5, Figure 5)
EXP4_SINGLE_RUNS_PAPER = 20  # independent runs for the single-option timing (Section 5.5)
EXP4_SINGLE_RUNS_RUN = 20  # executed runs for the single-option timing
EXP4_MULTI_RUNS_PAPER = 20  # independent runs for the multi-strike timing (Section 5.5)
EXP4_MULTI_RUNS_RUN = 4  # executed runs for the multi-strike timing (reduced for run time)
EXP4_SEED = 20240404  # RNG seed (not specified in the paper)

# ---------------------------------------------------------------- Exp 5: Heston European (Section 6.1)
HESTON_EU_V0 = 0.16070 ** 2  # initial variance (Cao, Kim, Zhang 2021; Section 6.1)
HESTON_EU_KAPPA = 9.589  # mean-reversion speed (Section 6.1)
HESTON_EU_THETA = 0.16562 ** 2  # long-run variance (Section 6.1)
HESTON_EU_XI = 0.332  # vol-of-vol (Section 6.1)
HESTON_EU_RHO = -0.246  # correlation (Section 6.1)
HESTON_EU_R = 0.02  # risk-free rate (Section 6.1)
HESTON_EU_STRIKES = [80.0, 90.0, 100.0, 110.0, 120.0]  # strikes (Section 6.1)
HESTON_EU_MATURITIES = [1.0 / 12.0, 1.0, 2.0]  # maturities in years (Section 6.1)
EXP5_PATHS = [10_000, 20_000, 40_000, 80_000]  # path counts (Section 6.1)
EXP5_STEPS_PER_YEAR = [24, 48, 96]  # Euler steps per year (Section 6.1)
EXP5_RUNS_PAPER = 15  # independent runs per configuration (Section 6.1)
EXP5_RUNS_RUN = 15  # executed independent runs
EXP5_TIMING_RUNS_PAPER = 20  # runs for the timing comparison (Section 6.1)
EXP5_TIMING_RUNS_RUN = 20  # executed timing runs
EXP5_TIMING_PATHS = 40_000  # paths of the timing comparison (Section 6.1)
EXP5_TIMING_STEPS_PER_YEAR = 48  # steps per year of the timing comparison (Section 6.1)
LEWIS_QUAD_LIMIT = 250  # maximum number of quad subintervals (Appendix C.1)
EXP5_SEED = 20240505  # RNG seed (not specified in the paper)

# ---------------------------------------------------------------- Exp 6: Heston Bermudan (Section 6.2)
HESTON_BM_V0 = 0.0348  # initial variance (Fang and Oosterlee 2011, Test 5)
HESTON_BM_KAPPA = 1.15  # mean-reversion speed (Section 6.2)
HESTON_BM_THETA = 0.0348  # long-run variance (Section 6.2)
HESTON_BM_XI = 0.39  # vol-of-vol (Section 6.2)
HESTON_BM_RHO = -0.64  # correlation (Section 6.2)
HESTON_BM_R = 0.04  # risk-free rate (Section 6.2)
HESTON_BM_K = 100.0  # strike (Section 6.2)
HESTON_BM_T = 0.25  # maturity in years (Section 6.2)
HESTON_BM_S0 = [90.0, 100.0, 110.0]  # initial asset prices (Section 6.2)
HESTON_BM_M = [20, 40, 60]  # numbers of exercise dates (Section 6.2)
HESTON_BM_STEPS = 120  # Euler steps over [0, T] (Section 6.2)
HESTON_BM_COS = {  # published COS prices keyed by (M, S_0) (Table D1)
    (20, 90.0): 9.9783714, (20, 100.0): 3.2047434, (20, 110.0): 0.9273568,
    (40, 90.0): 9.9916484, (40, 100.0): 3.2073345, (40, 110.0): 0.9281068,
    (60, 90.0): 9.9957789, (60, 100.0): 3.2079202, (60, 110.0): 0.9280425,
}
EXP6_PATHS = [5000, 10_000, 20_000]  # path counts (Section 6.2)
EXP6_RUNS_PAPER = 10  # independent runs per method and contract (Section 6.2)
EXP6_RUNS_RUN = 10  # executed independent runs
EXP6_SEED = 20240606  # RNG seed (not specified in the paper)
HESTON_AUX_KAPPA2 = 1.0  # auxiliary kappa_2 of the Heston specialization (Section 6)
HESTON_AUX_DELTA = 0.5  # delta_1 = delta_2 = 1/2 in the Heston specialization (Section 6)
RANK_SAFE_RCOND = 1e-10  # relative singular-value cut-off of the pseudo-inverse used when v' is constant (not specified in the paper)
