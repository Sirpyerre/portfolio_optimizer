import numpy as np
import pytest

from portfolio_optimizer.domain.finance import NumericalFailure, estimate, metrics


def test_sample_covariance_and_independent_portfolio_metrics() -> None:
    returns = np.array([[0.02, 0], [0, 0]])
    estimates = estimate(returns)
    assert estimates.covariance[0, 0] == pytest.approx(0.0504)
    assert estimates.factor.T @ estimates.factor == pytest.approx(estimates.covariance)
    revenue, volatility = metrics(estimates, np.array([0.5, 0.5]))
    assert revenue == pytest.approx(1.26)
    assert volatility == pytest.approx(np.sqrt(0.0504) / 2)


@pytest.mark.parametrize("invalid", [np.zeros((1, 2)), np.full((2, 2), np.nan)])
def test_invalid_estimates(invalid: np.ndarray) -> None:
    with pytest.raises(NumericalFailure):
        estimate(invalid)


def test_singular_covariance_and_cancelling_risk() -> None:
    estimates = estimate(np.array([[0.01, -0.01], [-0.01, 0.01]]))
    assert estimates.mean == pytest.approx([0, 0])
    assert estimates.covariance == pytest.approx(np.array([[0.0504, -0.0504], [-0.0504, 0.0504]]))
    assert metrics(estimates, np.array([0.5, 0.5])) == pytest.approx((0, 0), abs=1e-14)


@pytest.mark.parametrize("weights", [[1.0], [np.inf, 0.0], [[0.5, 0.5]]])
def test_metrics_reject_invalid_vector(weights) -> None:
    estimates = estimate(np.zeros((2, 2)))
    with pytest.raises(NumericalFailure):
        metrics(estimates, np.asarray(weights))
