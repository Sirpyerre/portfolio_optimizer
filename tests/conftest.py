from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from portfolio_optimizer.api.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as http:
        yield http


@pytest.fixture
def fixtures() -> Path:
    return Path(__file__).parent / "fixtures"
