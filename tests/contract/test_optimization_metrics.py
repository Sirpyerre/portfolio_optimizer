import math
from statistics import mean, stdev

import pytest
from fastapi.testclient import TestClient


def test_response_preserves_identifiers_and_zero_weight(client: TestClient) -> None:
    sample = b"Date,A US Equity,B,C\n2025-01-01,.02,0,-.01\n2025-01-02,0,0,-.01\n"
    risk = math.sqrt(252 * 0.0002) / 2
    response = client.post(
        "/optimize-portfolio",
        files={"file": ("returns.csv", sample, "text/csv")},
        data={"risk_level": repr(risk), "max_weight": "1"},
    )
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"optimal_portfolio"}
    weights = body["optimal_portfolio"]
    assert set(weights) == {"A US Equity", "B", "C"}
    assert weights["C"] == 0
    assert weights == pytest.approx({"A US Equity": 0.5, "B": 0.5, "C": 0}, abs=1e-7)
    assert sum(weights.values()) == pytest.approx(1, abs=1e-9)
    daily = [0.02 * weights["A US Equity"] - 0.01 * weights["C"], -0.01 * weights["C"]]
    assert 252 * mean(daily) == pytest.approx(1.26, abs=3e-7)
    assert math.sqrt(252) * stdev(daily) == pytest.approx(risk, abs=1e-10 + 1e-8 * risk)
