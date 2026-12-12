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
