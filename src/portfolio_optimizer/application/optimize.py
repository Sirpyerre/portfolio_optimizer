import numpy as np

from portfolio_optimizer.application.errors import infeasible, optimization_failed, resource_limit
from portfolio_optimizer.application.preprocessing import prepare_sample
from portfolio_optimizer.application.validation import parse_parameters
from portfolio_optimizer.domain.constraints import InfeasiblePortfolio, check_capacity
from portfolio_optimizer.domain.finance import NumericalFailure, estimate
from portfolio_optimizer.domain.optimization import optimize


def optimize_csv(
    data: bytes, risk: str, cap: str, max_rows: int, max_assets: int, timeout: float
) -> dict[str, float]:
    parameters = parse_parameters(risk, cap)
    sample = prepare_sample(data, max_rows, max_assets)
    try:
        check_capacity(len(sample.assets), parameters.weight_cap)
        estimates = estimate(sample.returns)
        weights = optimize(estimates, parameters.risk_limit, parameters.weight_cap, timeout)
    except InfeasiblePortfolio as exc:
        raise infeasible() from exc
    except TimeoutError as exc:
        raise resource_limit(503) from exc
    except (NumericalFailure, ArithmeticError, np.linalg.LinAlgError) as exc:
        raise optimization_failed() from exc
    return dict(zip(sample.assets, map(float, weights), strict=True))
