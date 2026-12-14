import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

type Vector = NDArray[np.float64]
type Matrix = NDArray[np.float64]

TRADING_DAYS = 252


class NumericalFailure(Exception):
    pass


@dataclass(frozen=True)
class Estimates:
    mean: Vector
    covariance: Matrix
    factor: Matrix


def estimate(returns: Matrix) -> Estimates:
    if returns.ndim != 2 or min(returns.shape) < 2 or not np.isfinite(returns).all():
        raise NumericalFailure
    with np.errstate(over="raise", invalid="raise"):
        daily_mean = returns.mean(axis=0)
        mean = TRADING_DAYS * daily_mean
        centered = (returns - daily_mean) * math.sqrt(TRADING_DAYS / (len(returns) - 1))
        covariance = centered.T @ centered
        factor = np.linalg.qr(centered, mode="r")
    if not all(np.isfinite(x).all() for x in (mean, covariance, factor)):
        raise NumericalFailure
    scale = float(np.max(np.abs(covariance)))
    if np.max(np.abs(covariance - covariance.T)) > 1e-12 * scale:
        raise NumericalFailure
    if np.linalg.eigvalsh(covariance)[0] < -1e-10 * scale:
        raise NumericalFailure
    return Estimates(mean, covariance, factor)


def metrics(estimates: Estimates, weights: Vector) -> tuple[float, float]:
    count = len(estimates.mean)
    if (
        weights.shape != (count,)
        or estimates.covariance.shape != (count, count)
        or estimates.factor.ndim != 2
        or estimates.factor.shape[1] != count
        or not np.isfinite(weights).all()
    ):
        raise NumericalFailure
    revenue = float(estimates.mean @ weights)
    variance = float(weights @ estimates.covariance @ weights)
    scale = float(np.max(np.abs(estimates.covariance)))
    if not math.isfinite(revenue) or not math.isfinite(variance) or variance < -1e-12 * scale:
        raise NumericalFailure
    volatility = float(np.linalg.norm(estimates.factor @ weights))
    if not math.isfinite(volatility) or not math.isclose(
        max(0.0, variance), volatility * volatility, rel_tol=1e-8, abs_tol=1e-12 * scale
    ):
        raise NumericalFailure
    return revenue, volatility
