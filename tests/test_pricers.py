import numpy as np
import pytest

from data.generate_synthetic import simulate_gdmr
from exp.exp5_heston_european import heston_eu_params, simulate_m0_b0
from src import config
from src.european import conditional_mc_put, lewis_put_price, plain_mc_put
from src.hybrid_lsmc import hybrid_basis, hybrid_price, truncated_inverse_solve
from src.model import gdmr_params, heston_params
from src.plain_lsmc import plain_basis, price_plain_lsmc


@pytest.mark.parametrize("strike,maturity,expected", [(100, 1.0, 5.547076), (100, 1 / 12, 1.770094),
                                                      (100, 2.0, 7.283099), (80, 1.0, 0.525339)])
def test_lewis_prices_match_table_c1(strike, maturity, expected):
    assert lewis_put_price(strike, maturity, heston_eu_params()) == pytest.approx(expected, abs=2e-6)


def test_conditional_mc_matches_lewis_and_has_lower_variance():
    p = heston_eu_params()
    ref = lewis_put_price(100.0, 1.0, p)
    cond, plain = [], []
    for seed in range(8):
        rng = np.random.default_rng(seed)
        m0, b0 = simulate_m0_b0(p, 1.0, 48, 20000, rng)
        cond.append(conditional_mc_put(m0, b0, 100.0, p.r, 1.0))
        plain.append(plain_mc_put(m0, b0, 100.0, p.r, 1.0, rng.standard_normal(20000)))
    assert abs(np.mean(cond) - ref) < 0.03
    assert np.std(cond) < np.std(plain)


def test_conditional_mc_zero_variance_is_intrinsic():
    m0 = np.log(np.array([90.0, 110.0]))
    value = conditional_mc_put(m0, np.zeros(2), 100.0, 0.0, 1.0)
    assert value == pytest.approx(5.0)


def test_basis_dimensions():
    x = np.linspace(80, 120, 7)
    assert plain_basis(x, x * 0 + 0.1, x * 0 + 0.1, 100.0, 100.0, 0.078).shape == (7, 16)
    assert hybrid_basis(x * 0 + 0.1, x * 0 + 0.1, 0.2, 0.2).shape == (7, 10)


def test_truncated_inverse_returns_zero_when_norm_exceeds_R():
    gram = np.diag([1.0, 1e-6])
    rhs = np.ones((2, 3))
    assert np.all(truncated_inverse_solve(gram, rhs, 10.0, False) == 0)
    assert np.allclose(truncated_inverse_solve(gram, rhs, 1e9, False), np.linalg.solve(gram, rhs))


def test_hybrid_single_exercise_equals_european_heston_value():
    p = heston_params(100.0, config.HESTON_BM_V0, config.HESTON_BM_KAPPA, config.HESTON_BM_THETA,
                      config.HESTON_BM_XI, config.HESTON_BM_RHO, config.HESTON_BM_R)
    sim = simulate_gdmr(p, 0.25, 1, 20, 20000, np.random.default_rng(5), with_asset=False)
    out = hybrid_price(sim, p, 100.0, 0.25, rank_safe=True, report_continuation=True)
    heston_eu = heston_params(100.0, config.HESTON_BM_V0, config.HESTON_BM_KAPPA, config.HESTON_BM_THETA,
                              config.HESTON_BM_XI, config.HESTON_BM_RHO, config.HESTON_BM_R)
    from src.european import lewis_put_price as lewis
    assert out["price"] == pytest.approx(lewis(100.0, 0.25, heston_eu), abs=0.05)
    assert out["se"] < 0.05


def test_hybrid_and_plain_bermudan_agree_on_small_sample():
    p = gdmr_params()
    rng = np.random.default_rng(7)
    sim_s = simulate_gdmr(p, 1.0, 12, 2, 20000, rng, True)
    sim_h = simulate_gdmr(p, 1.0, 12, 2, 20000, rng, False)
    plain = price_plain_lsmc(sim_s["S"], sim_s["v"], sim_s["w"], 100.0, p, 1.0)
    hybrid = hybrid_price(sim_h, p, 100.0, 1.0)
    assert abs(plain["price"] - hybrid["price"]) < 0.8
    assert hybrid["se"] < plain["se"]
    assert hybrid["price"] >= max(100.0 - 100.0, 0.0)


def test_bermudan_price_bounds_and_monotonicity_in_strike():
    p = gdmr_params()
    sim = simulate_gdmr(p, 1.0, 12, 2, 10000, np.random.default_rng(8), True)
    prices = [price_plain_lsmc(sim["S"], sim["v"], sim["w"], k, p, 1.0)["price"] for k in (70.0, 100.0, 110.0)]
    assert prices[0] < prices[1] < prices[2]
    assert prices[2] <= 110.0


def test_plain_lsmc_requires_an_exercise_date():
    with pytest.raises(ValueError):
        price_plain_lsmc(np.ones((5, 1)), np.ones((5, 1)), np.ones((5, 1)), 100.0, gdmr_params(), 1.0)
