import math
from statistics import mean, stdev

import pytest
from fastapi.testclient import TestClient


def test_equivalent_requests_preserve_analytical_optimum(client: TestClient) -> None:
    risk = math.sqrt(252) * stdev([0.02, 0]) / 2
    samples = (
        b"Date,A,B\n2025-01-01,0.02,0\n2025-01-02,0,0\n",
        b",B,A\r\n2025-01-02,0,0\r\n2025-01-01,0,2e-2\r\n",
    )
    for sample in samples:
        response = client.post(
            "/optimize-portfolio",
            files={"file": ("returns.csv", sample)},
            data={"risk_level": str(risk), "max_weight": "1"},
        )
        assert response.status_code == 200
        weights = response.json()["optimal_portfolio"]
        assert weights == pytest.approx({"A": 0.5, "B": 0.5}, abs=1e-7)
        portfolio = [weights["A"] * 0.02, 0.0]
        assert 252 * mean(portfolio) == pytest.approx(1.26, abs=3e-7)
        assert math.sqrt(252) * stdev(portfolio) <= risk + 1e-10 + 1e-8 * risk
