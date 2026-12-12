import math
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from portfolio_optimizer.application.errors import invalid_parameters

DECIMAL_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


@dataclass(frozen=True)
class Parameters:
    risk_limit: float
    weight_cap: Decimal


def parse_parameters(risk: str, cap: str) -> Parameters:
    try:
        if not all(DECIMAL_NUMBER.fullmatch(item) for item in (risk, cap)):
            raise invalid_parameters()
        risk_decimal, cap_decimal = Decimal(risk), Decimal(cap)
        risk_limit = float(risk_decimal)
        if (
            risk_decimal < 0
            or not math.isfinite(risk_limit)
            or (risk_decimal != 0 and risk_limit == 0)
            or not 0 < cap_decimal <= 1
            or float(cap_decimal) == 0
        ):
            raise invalid_parameters()
    except (InvalidOperation, ValueError, OverflowError) as exc:
        raise invalid_parameters() from exc
    return Parameters(risk_limit, cap_decimal)
