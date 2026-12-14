import asyncio
import json
from pathlib import Path

from fastapi.testclient import TestClient

CONTRACT = Path(__file__).resolve().parents[2] / (
    "specs/001-portfolio-optimization-api/contracts/openapi.json"
)


def _contract_shape(value, schemas):
    if isinstance(value, dict):
        if "$ref" in value:
            return _contract_shape(schemas[value["$ref"].rsplit("/", 1)[1]], schemas)
        return {
            key: _contract_shape(item, schemas)
            for key, item in value.items()
            if key not in {"title", "description", "example", "examples"}
        }
    if isinstance(value, list):
        return [_contract_shape(item, schemas) for item in value]
    return value


def test_live_openapi_matches_versioned_contract(client: TestClient) -> None:
    expected = json.loads(CONTRACT.read_text())
    response = client.get("/openapi.json")
    assert response.status_code == 200
    actual = response.json()
    assert actual["openapi"] == expected["openapi"]
    assert actual["info"] == expected["info"]
    assert actual.get("security", []) == expected["security"]
    assert _contract_shape(actual["paths"], actual["components"]["schemas"]) == _contract_shape(
        expected["paths"], expected["components"]["schemas"]
    )


def test_health_works_without_free_optimization_slot(client: TestClient) -> None:
    async def check_health() -> None:
        async with client.app.state.slot:
            response = client.get("/health")
            assert response.status_code == 200
            assert response.json() == {"status": "ok"}

    asyncio.run(check_health())


def test_interactive_docs_reference_openapi(client: TestClient) -> None:
    response = client.get("/docs")
    assert response.status_code == 200
    assert '<html lang="es">' in response.text
    assert "SwaggerUIBundle" in response.text
    assert "/openapi.json" in response.text
