import math
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


def submit(client: TestClient, path: Path, limit: float, cap: str = "1"):
    return client.post(
        "/optimize-portfolio",
        files={"file": ("returns.csv", path.read_bytes())},
        data={"risk_level": str(limit), "max_weight": cap},
    )


def test_active_cap_and_relaxation(client: TestClient, fixtures: Path) -> None:
    path = fixtures / "risk_tradeoff_returns.csv"
    full_volatility = math.sqrt(0.0504)
    tight = submit(client, path, full_volatility / 2)
    loose = submit(client, path, 0.75 * full_volatility)
    assert tight.status_code == loose.status_code == 200, (tight.text, loose.text)
    w_tight = tight.json()["optimal_portfolio"]["ASSET_A"]
    w_loose = loose.json()["optimal_portfolio"]["ASSET_A"]
    assert w_tight == pytest.approx(0.5, abs=1e-8)
    assert w_loose == pytest.approx(0.75, abs=1e-8)
    assert 2.52 * w_loose >= 2.52 * w_tight


def test_zero_risk_and_certified_infeasibility(client: TestClient, fixtures: Path) -> None:
    zero = submit(client, fixtures / "two_asset_returns.csv", 0, "0.60")
    assert zero.status_code == 200, zero.text
    assert zero.json()["optimal_portfolio"] == pytest.approx({"ASSET_A": 0.5, "ASSET_B": 0.5})
    for limit in (0.0, 0.01):
        impossible = submit(client, fixtures / "risk_tradeoff_returns.csv", limit, "0.60")
        assert impossible.status_code == 422, impossible.text
        assert impossible.json()["error"]["code"] == "infeasible_constraints"
