import math
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient


def test_assessment_multipart_contract(client: TestClient, fixtures: Path) -> None:
    data = (fixtures / "assessment_like_returns.csv").read_bytes()
    response = client.post(
        "/optimize-portfolio",
        files={"file": ("returns.csv", data, "text/csv")},
        data={"risk_level": "1.0", "max_weight": "0.15"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == {"optimal_portfolio"}
    weights = body["optimal_portfolio"]
    assert set(weights) == set(data.decode().splitlines()[0].split(",")[1:])
    assert all(math.isfinite(w) and -1e-9 <= w <= 0.15 + 1e-9 for w in weights.values())
    assert math.isclose(sum(weights.values()), 1, abs_tol=1e-9)
    rows = np.loadtxt(
        fixtures / "assessment_like_returns.csv", delimiter=",", skiprows=2, usecols=range(1, 13)
    )
    allocations = np.array(
        [weights[asset] for asset in data.decode().splitlines()[0].split(",")[1:]]
    )
    assert np.std(rows @ allocations, ddof=1) * math.sqrt(252) <= 1 + 1e-8
