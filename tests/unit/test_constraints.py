from decimal import Decimal

import pytest

from portfolio_optimizer.application.errors import ServiceError
from portfolio_optimizer.application.validation import parse_parameters
from portfolio_optimizer.domain.constraints import InfeasiblePortfolio, check_capacity


@pytest.mark.parametrize("cap", ["0", "-.1", "1.0001", "NaN", "inf", "-inf"])
def test_invalid_asset_caps(cap: str) -> None:
    with pytest.raises(ServiceError, match="parámetros") as failure:
        parse_parameters("1", cap)
    assert failure.value.code == "invalid_parameters"


def test_capacity_uses_original_decimal() -> None:
    assert check_capacity(4, Decimal(".25"))
    assert not check_capacity(4, parse_parameters("1", "1").weight_cap)
    with pytest.raises(InfeasiblePortfolio):
        check_capacity(4, Decimal(".249999999999999999999999999999999"))
