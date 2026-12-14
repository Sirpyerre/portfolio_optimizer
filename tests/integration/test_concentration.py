from unittest.mock import patch

from fastapi.testclient import TestClient

from portfolio_optimizer.application.optimize import optimize_csv
from portfolio_optimizer.infrastructure.execution import OptimizationWorker


def test_infeasible_cap_rejected_before_solver(client: TestClient, monkeypatch) -> None:
    async def run_locally(self, data, risk, cap):
        settings = self.settings
        return optimize_csv(data, risk, cap, settings.max_rows, settings.max_assets, 1)

    monkeypatch.setattr(OptimizationWorker, "run", run_locally)
    with patch("portfolio_optimizer.application.optimize.optimize") as solver:
        response = client.post(
            "/optimize-portfolio",
            files={
                "file": (
                    "returns.csv",
                    b"Date,A,B,C,D,E\n2025-01-01,0,0,0,0,0\n2025-01-02,0,0,0,0,0\n",
                )
            },
            data={"risk_level": "1", "max_weight": ".15"},
        )
        solver.assert_not_called()
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "infeasible_constraints"


def test_uniform_portfolio_must_respect_risk(client: TestClient) -> None:
    for risk, expected in (("1", 200), ("0", 422)):
        response = client.post(
            "/optimize-portfolio",
            files={
                "file": ("returns.csv", b"Date,A,B,C,D\n2025-01-01,.02,0,0,0\n2025-01-02,0,0,0,0\n")
            },
            data={"risk_level": risk, "max_weight": ".25"},
        )
        assert response.status_code == expected
        if expected == 200:
            assert response.json() == {"optimal_portfolio": dict.fromkeys("ABCD", 0.25)}
        else:
            assert response.json()["error"]["code"] == "infeasible_constraints"
