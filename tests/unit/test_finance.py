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
