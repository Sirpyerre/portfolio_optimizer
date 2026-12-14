import logging
from pathlib import Path

from fastapi.testclient import TestClient


def test_upload_name_and_data_are_not_written_or_logged(
    client: TestClient, tmp_path: Path, caplog
) -> None:
    caplog.set_level(logging.INFO)
    filename = tmp_path / "private-sample.csv"
    marker = "PRIVATE_TICKER"
    data = f"Date,{marker},B\n2025-01-01,NaN,0\n2025-01-02,0,0\n".encode()
    response = client.post(
        "/optimize-portfolio",
        files={"file": (str(filename), data, "text/csv")},
        data={"risk_level": "1", "max_weight": "1"},
    )
    assert response.status_code == 422
    assert not list(tmp_path.iterdir())
    for sensitive in (str(filename), marker, "Traceback"):
        assert sensitive not in caplog.text
        assert sensitive not in response.text
