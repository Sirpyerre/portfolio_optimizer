from decimal import Decimal
from fractions import Fraction

import numpy as np

from portfolio_optimizer.domain.finance import NumericalFailure, Vector

WEIGHT_TOLERANCE = 1e-9


class InfeasiblePortfolio(Exception):
    pass


def check_capacity(count: int, cap: Decimal) -> bool:
    capacity = count * Fraction(cap)
    if capacity < 1:
        raise InfeasiblePortfolio
    return capacity == 1


def verify_weights(weights: Vector, count: int, cap: float) -> Vector:
    if weights.shape != (count,) or not np.isfinite(weights).all():
        raise NumericalFailure
    if (
        np.min(weights) < -WEIGHT_TOLERANCE
        or np.max(weights) > cap + WEIGHT_TOLERANCE
        or abs(float(np.sum(weights)) - 1) > WEIGHT_TOLERANCE
    ):
        raise NumericalFailure
    repaired = np.clip(weights, 0, cap)
    residual = 1.0 - float(np.sum(repaired))
    for index, weight in enumerate(repaired):
        adjustment = (
            min(residual, cap - float(weight)) if residual > 0 else max(residual, -float(weight))
        )
        repaired[index] += adjustment
        residual -= adjustment
        if residual == 0:
            break
    if (
        np.max(np.abs(repaired - weights)) > WEIGHT_TOLERANCE
        or abs(float(np.sum(repaired)) - 1) > WEIGHT_TOLERANCE
    ):
        raise NumericalFailure
    return repaired


def support(coefficients: Vector, cap: Decimal, *, minimize: bool = False) -> float:
    ordered = np.argsort(coefficients if minimize else -coefficients, kind="stable")
    remaining, capacity = Fraction(1), Fraction(cap)
    terms = []
    for index in ordered:
        allocation = min(remaining, capacity)
        terms.append(float(allocation) * float(coefficients[index]))
        remaining -= allocation
        if not remaining:
            break
    if remaining:
        raise NumericalFailure
    return float(np.sum(terms))


def risk_tolerance(limit: float, volatility: float) -> float:
    return 1e-10 + 1e-8 * max(limit, volatility)
