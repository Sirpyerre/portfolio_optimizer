import pytest
from fastapi.testclient import TestClient

from portfolio_optimizer.api.main import create_app
from portfolio_optimizer.infrastructure.config import Settings

VALID = b"Date,A,B\n2025-01-02,0,0\n2025-01-03,0,0\n"


@pytest.mark.parametrize(
    ("data", "status", "code"),
    [
        (b"Date,A,A\n", 422, "duplicate_asset"),
        (b"Date,A,B\n2025-01-02,0,0\n2025-01-02,0,0\n", 422, "duplicate_observation"),
        (b"Date,A,B\n2025-01-02,0,0\n", 422, "insufficient_data"),
        (b"Date,A,B\n2025-01-02,0\n", 422, "invalid_csv"),
        (b"Date,A,B\n2025-02-30,0,0\n", 422, "invalid_csv"),
        (b"Bad,A,B\n", 422, "invalid_csv"),
        (b"Date,A, \n", 422, "invalid_csv"),
        (
            b"Date,A,B\n2025-01-02,NaN,NaN\n2025-01-03,0,0\n2025-01-04,0,0\n",
            422,
            "invalid_numeric_data",
        ),
        (b"\xff", 415, "unsupported_format"),
    ],
)
def test_csv_errors(client: TestClient, data: bytes, status: int, code: str) -> None:
    response = client.post(
        "/optimize-portfolio",
        files={"file": ("returns.csv", data)},
        data={"risk_level": "1", "max_weight": "1"},
    )
    assert response.status_code == status
    assert set(response.json()) == {"error"}
    assert response.json()["error"]["code"] == code


@pytest.mark.parametrize(
    ("risk", "cap"), [("-1", "1"), ("nan", "1"), ("1", "1.1"), ("1e9999", "1")]
)
def test_parameter_errors(client: TestClient, risk: str, cap: str) -> None:
    response = client.post(
        "/optimize-portfolio",
        files={"file": ("returns.csv", VALID)},
        data={"risk_level": risk, "max_weight": cap},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_parameters"


def test_form_validation_and_file_limit() -> None:
    with TestClient(create_app(Settings(max_file_bytes=32))) as client:
        missing = client.post("/optimize-portfolio", files={"file": ("returns.csv", b"csv")})
        bad_type = client.post("/optimize-portfolio", json={})
        too_large = client.post(
            "/optimize-portfolio",
            files={"file": ("returns.csv", VALID)},
            data={"risk_level": "1", "max_weight": "1"},
        )
    assert missing.status_code == 400
    assert bad_type.status_code == 415
    assert too_large.status_code == 413
