import numpy as np
import pytest

from data.generate_synthetic import simulate_gdmr
from src import config
from src.metrics import aggregate_rmse, error_bars, relative_error, rmse
from src.model import correlation_matrix, gdmr_params, heston_params, projection_coefficients


def test_projection_coefficients_match_paper_values():
    p = gdmr_params()
    beta2, beta3, sigma_perp2 = projection_coefficients(p)
    assert beta2 == pytest.approx((p.rho12 - p.rho13 * p.rho23) / (1 - p.rho23 ** 2))
    assert beta3 == pytest.approx((p.rho13 - p.rho12 * p.rho23) / (1 - p.rho23 ** 2))
    assert sigma_perp2 == pytest.approx(0.00225, abs=2e-5)


def test_correlation_matrix_positive_definite():
    corr = correlation_matrix(gdmr_params())
    assert np.all(np.linalg.eigvalsh(corr) > 0)
    assert np.linalg.det(corr) == pytest.approx(0.0015, abs=2e-4)


def test_heston_specialization_projection():
    p = heston_params(100.0, 0.0348, 1.15, 0.0348, 0.39, -0.64, 0.04)
    beta2, beta3, sigma_perp2 = projection_coefficients(p)
    assert (beta2, beta3) == pytest.approx((-0.64, 0.0))
    assert sigma_perp2 == pytest.approx(0.5904)


def test_simulated_variances_nonnegative_and_shapes():
    rng = np.random.default_rng(1)
    sim = simulate_gdmr(gdmr_params(), 1.0, 12, 2, 2000, rng, with_asset=True)
    assert sim["v"].shape == sim["w"].shape == sim["S"].shape == (2000, 13)
    assert (sim["v"] >= 0).all() and (sim["w"] >= 0).all() and (sim["S"] > 0).all()
    assert np.allclose(sim["v"][:, 0], config.V0) and np.allclose(sim["S"][:, 0], config.S0)


def test_path_statistics_shapes_and_signs():
    rng = np.random.default_rng(2)
    sim = simulate_gdmr(gdmr_params(), 1.0, 12, 4, 500, rng, with_asset=False)
    assert sim["Z"].shape == sim["I"].shape == sim["B"].shape == (500, 12)
    assert (sim["B"] >= 0).all()


def test_batching_does_not_change_shape():
    rng = np.random.default_rng(3)
    sim = simulate_gdmr(gdmr_params(), 1.0, 12, 1, 1000, rng, with_asset=True, batch=300)
    assert sim["S"].shape == (1000, 13)


def test_invalid_simulation_arguments_raise():
    with pytest.raises(ValueError):
        simulate_gdmr(gdmr_params(), 1.0, 12, 0, 10, np.random.default_rng(0), True)


def test_relative_error_and_bars():
    assert relative_error(10.5, 10.0) == pytest.approx(0.05)
    lo, hi = error_bars(10.0, 1.0, 10.5)
    assert lo == 0.0 and hi == pytest.approx(abs(10.0 - 1.96 - 10.5) / 10.5)
    lo, hi = error_bars(10.0, 0.1, 11.0)
    assert 0 < lo < hi


def test_rmse_definitions():
    assert rmse(np.array([1.0, 3.0]), 2.0) == pytest.approx(1.0)
    assert aggregate_rmse(np.array([3.0, 4.0])) == pytest.approx(np.sqrt(12.5))
