import math
from decimal import Decimal

import clarabel
import numpy as np
from scipy import sparse

from portfolio_optimizer.domain.constraints import (
    InfeasiblePortfolio,
    check_capacity,
    risk_tolerance,
    support,
    verify_weights,
)
from portfolio_optimizer.domain.finance import Estimates, NumericalFailure, Vector, metrics


def optimize(
    estimates: Estimates, risk_limit: float, weight_cap: Decimal, timeout: float
) -> Vector:
    count = len(estimates.mean)
    cap = float(weight_cap)
    if check_capacity(count, weight_cap):
        weights = np.full(count, 1 / count)
        _, volatility = metrics(estimates, weights)
        if volatility - risk_limit > risk_tolerance(risk_limit, volatility):
            raise InfeasiblePortfolio
        return weights

    identity = sparse.eye(count, format="csc")
    blocks = [sparse.csc_matrix(np.ones((1, count))), -identity, identity]
    rhs = [1.0, *np.zeros(count), *np.full(count, cap)]
    cones = [clarabel.ZeroConeT(1), clarabel.NonnegativeConeT(2 * count)]
    factor = estimates.factor
    rows = factor.shape[0]
    if risk_limit > 0:
        blocks.append(sparse.csc_matrix((1, count)))
        rhs.append(risk_limit)
        cones.append(clarabel.SecondOrderConeT(rows + 1))
    else:
        cones.append(clarabel.ZeroConeT(rows))
    blocks.append(sparse.csc_matrix(-factor))
    rhs.extend(np.zeros(rows))

    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.max_iter = 200
    settings.time_limit = timeout
    settings.tol_gap_abs = settings.tol_gap_rel = settings.tol_feas = 1e-9
    settings.max_threads = 1
    solver = clarabel.DefaultSolver(
        sparse.csc_matrix((count, count)),
        -estimates.mean,
        sparse.vstack(blocks, format="csc"),
        np.asarray(rhs),
        cones,
        settings,
    )
    solution = solver.solve()
    status = str(solution.status)
    if status == "MaxTime":
        raise TimeoutError
    if status not in {"Solved", "PrimalInfeasible"}:
        raise NumericalFailure

    dual = np.asarray(solution.z[1 + 2 * count :], dtype=np.float64)
    if not np.isfinite(dual).all() or len(dual) != rows + int(risk_limit > 0):
        raise NumericalFailure
    direction = dual[1:] if risk_limit > 0 else dual
    norm = float(np.linalg.norm(direction))
    if not math.isfinite(norm):
        raise NumericalFailure
    if status == "PrimalInfeasible":
        if norm > 0:
            lower = support(factor.T @ (-direction / norm), weight_cap, minimize=True)
            if math.isfinite(lower) and lower - risk_limit > risk_tolerance(risk_limit, lower):
                raise InfeasiblePortfolio
        raise NumericalFailure

    weights = verify_weights(np.asarray(solution.x, dtype=np.float64), count, cap)
    revenue, volatility = metrics(estimates, weights)
    if volatility - risk_limit > risk_tolerance(risk_limit, volatility):
        raise NumericalFailure
    constant = 0.0
    if risk_limit > 0:
        alpha = float(dual[0])
        if norm - alpha > 1e-9 * max(1.0, norm, abs(alpha)):
            raise NumericalFailure
        constant = max(alpha, norm) * risk_limit
    upper = constant + support(estimates.mean + factor.T @ direction, weight_cap)
    gap = upper - revenue
    if not math.isfinite(gap) or abs(gap) > 1e-9 + 1e-8 * max(abs(upper), abs(revenue)):
        raise NumericalFailure
    return weights
