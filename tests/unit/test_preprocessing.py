import pytest

from portfolio_optimizer.application.errors import InvalidData
from portfolio_optimizer.application.preprocessing import prepare_sample


def test_preserves_returns_and_sorts_dates() -> None:
    sample = prepare_sample(
        b",Asset One,Asset Two\n2025-01-08,1E-2,0\n2025-01-02,,\n2025-01-03,0,-2e-2\n",
        10,
        4,
    )
    assert sample.assets == ("Asset One", "Asset Two")
    assert sample.returns.tolist() == [[0, -0.02], [0.01, 0]]


@pytest.mark.parametrize("token", ["NaN", "inf", ""])
def test_rejects_invalid_returns(token: str) -> None:
    data = f"Date,A,B\n2025-01-02,{token},0\n2025-01-03,0,0\n"
    with pytest.raises(InvalidData):
        prepare_sample(data.encode(), 10, 4)
