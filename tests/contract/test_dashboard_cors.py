from fastapi.testclient import TestClient

from portfolio_optimizer.api.main import create_app
from portfolio_optimizer.infrastructure.config import Settings


def test_dashboard_cors_allows_only_configured_origin() -> None:
    origin = "http://127.0.0.1:4321"
    with TestClient(create_app(Settings(cors_allowed_origins=(origin,)))) as client:
        for incoming, status in ((origin, 200), ("https://other.example", 400)):
            response = client.options(
                "/optimize-portfolio",
                headers={"Origin": incoming, "Access-Control-Request-Method": "POST"},
            )
            assert response.status_code == status
            assert response.headers.get("access-control-allow-origin") == (
                origin if status == 200 else None
            )
        response = client.post("/optimize-portfolio", headers={"Origin": origin})
        assert response.status_code == 415
        assert response.json()["error"]["code"] == "unsupported_format"
        assert response.headers["access-control-allow-origin"] == origin
        assert "access-control-allow-credentials" not in response.headers


def test_dashboard_origins_load_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:4321, https://panel.example")
    assert Settings.from_environment().cors_allowed_origins == (
        "http://localhost:4321",
        "https://panel.example",
    )
