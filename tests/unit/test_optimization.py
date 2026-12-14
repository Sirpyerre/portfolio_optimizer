from decimal import Decimal

import numpy as np
import pytest

from portfolio_optimizer.domain.constraints import InfeasiblePortfolio, verify_weights
from portfolio_optimizer.domain.finance import NumericalFailure, estimate
from portfolio_optimizer.domain.optimization import optimize


def test_uniform_allocation_still_checks_volatility() -> None:
    estimates = estimate(np.array([[0.02, 0], [0, 0]]))
    assert optimize(estimates, 1, Decimal(".5"), 2).tolist() == [0.5, 0.5]
    with pytest.raises(InfeasiblePortfolio):
        optimize(estimates, 0, Decimal(".5"), 2)
    with pytest.raises(InfeasiblePortfolio):
        optimize(estimates, 1, Decimal(".49999999999999999999"), 2)


@pytest.mark.parametrize("values", [[-0.1, 1.1], [0.2, 0.2], [0.5, np.inf], [1.0]])
def test_rejects_invalid_weights(values: list[float]) -> None:
    with pytest.raises(NumericalFailure):
        verify_weights(np.array(values), 2, 1.0)


def test_inconclusive_infeasibility_is_numerical_error(monkeypatch: pytest.MonkeyPatch) -> None:
    from types import SimpleNamespace

    import clarabel

    estimates = estimate(np.array([[0.02, 0], [0, 0]]))
    fake = SimpleNamespace(solve=lambda: SimpleNamespace(status="PrimalInfeasible", z=np.zeros(7)))
    monkeypatch.setattr(clarabel, "DefaultSolver", lambda *args: fake)
    with pytest.raises(NumericalFailure):
        optimize(estimates, 0, Decimal(".6"), 2)


def test_constant_returns_maximize_at_weight_bound() -> None:
    estimates = estimate(np.array([[0.02, 0.01, 0], [0.02, 0.01, 0]]))
    weights = optimize(estimates, 0, Decimal(".6"), 2)
    assert weights == pytest.approx([0.6, 0.4, 0], abs=1e-9)


def test_tied_optimum_is_feasible_and_has_expected_value() -> None:
    estimates = estimate(np.array([[0.02, 0.02, 0], [0.02, 0.02, 0]]))
    weights = optimize(estimates, 0, Decimal(".75"), 2)
    assert sum(weights) == pytest.approx(1, abs=1e-9)
    assert all(0 <= weight <= 0.75 for weight in weights)
    assert np.dot(weights, [5.04, 5.04, 0]) == pytest.approx(5.04, abs=1e-8)


@pytest.mark.parametrize(
    ("status", "dual", "weights", "error"),
    [
        ("AlmostSolved", [0, 0, 0], [1, 0], NumericalFailure),
        ("MaxTime", [0, 0, 0], [1, 0], TimeoutError),
        ("Solved", [0, np.nan, 0], [0, 1], NumericalFailure),
        ("Solved", [-1, 0, 0], [0, 1], NumericalFailure),
        ("Solved", [0, 0, 0], [0, 1], NumericalFailure),
        ("Solved", [0, 0, 0], [1.01, -0.01], NumericalFailure),
        ("PrimalInfeasible", [0, 0, 0], [0, 1], NumericalFailure),
    ],
)
def test_solver_status_and_certificates_are_verified(
    status, dual, weights, error, monkeypatch: pytest.MonkeyPatch
) -> None:
    from types import SimpleNamespace

    import clarabel

    estimates = estimate(np.array([[0.02, 0], [0, 0]]))
    result = SimpleNamespace(status=status, z=[0.0] * 5 + dual, x=weights)
    monkeypatch.setattr(
        clarabel, "DefaultSolver", lambda *args: SimpleNamespace(solve=lambda: result)
    )
    with pytest.raises(error):
        optimize(estimates, 1, Decimal(1), 2)
