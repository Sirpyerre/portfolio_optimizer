import asyncio
import sys

import pytest
from fastapi import Request
from fastapi.testclient import TestClient

from portfolio_optimizer.api.main import create_app
from portfolio_optimizer.api.multipart import receive_upload
from portfolio_optimizer.application.errors import ServiceError
from portfolio_optimizer.infrastructure import execution
from portfolio_optimizer.infrastructure.config import Settings

FORM = {"risk_level": "1", "max_weight": "1"}
CSV = b"Date,A,B\n2025-01-01,0,0\n2025-01-02,0,0\n"


@pytest.mark.parametrize("streamed", [False, True])
def test_body_limit_with_and_without_content_length(streamed: bool) -> None:
    headers = {"Content-Type": "multipart/form-data; boundary=example"}
    body = (
        b'--example\r\nContent-Disposition: form-data; name="file"; filename="returns.csv"\r\n\r\n'
    )
    chunks = [body + b"0" * 70, b"0" * 70, b"0" * 70]
    with TestClient(create_app(Settings(max_file_bytes=200, max_body_bytes=256))) as client:
        response = client.post(
            "/optimize-portfolio",
            headers=headers,
            content=iter(chunks) if streamed else b"".join(chunks),
        )
    assert ("content-length" in response.request.headers) is not streamed
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "resource_limit_exceeded"


@pytest.mark.parametrize(
    "data",
    [CSV + b"2025-01-03,0,0\n", b"Date,A,B,C\n2025-01-01,0,0,0\n2025-01-02,0,0,0\n"],
)
def test_dataset_limits(data: bytes) -> None:
    with TestClient(create_app(Settings(max_rows=2, max_assets=2))) as client:
        response = client.post(
            "/optimize-portfolio", files={"file": ("returns.csv", data)}, data=FORM
        )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "resource_limit_exceeded"


def test_upload_receive_timeout() -> None:
    async def receive():
        await asyncio.Event().wait()

    request = Request(
        {
            "type": "http",
            "headers": [(b"content-type", b"multipart/form-data; boundary=example")],
        },
        receive,
    )
    with pytest.raises(ServiceError) as error:
        asyncio.run(receive_upload(request, Settings(receive_timeout=0.01)))
    assert error.value.status == 503
    assert error.value.code == "resource_limit_exceeded"


@pytest.mark.parametrize("spawn_delay", [0, 0.075])
def test_timeout_reaps_worker_and_releases_slot(monkeypatch, spawn_delay: float) -> None:
    spawn = asyncio.create_subprocess_exec
    workers = []

    async def slow_spawn(*args, **kwargs):
        if workers:
            return await spawn(*args, **kwargs)
        worker = await spawn(sys.executable, "-c", "import time; time.sleep(30)", **kwargs)
        workers.append(worker)
        await asyncio.sleep(spawn_delay)
        return worker

    monkeypatch.setattr(execution.asyncio, "create_subprocess_exec", slow_spawn)
    with TestClient(create_app(Settings(work_timeout=0.05, worker_startup_timeout=0.05))) as client:
        response = client.post(
            "/optimize-portfolio", files={"file": ("returns.csv", CSV)}, data=FORM
        )
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "resource_limit_exceeded"
        assert workers[0].returncode is not None
        rejected = client.post("/optimize-portfolio", json={})
        assert rejected.status_code == 415


def test_worker_is_reused_and_reaped_on_shutdown(monkeypatch) -> None:
    spawn = asyncio.create_subprocess_exec
    workers = []

    async def track_spawn(*args, **kwargs):
        worker = await spawn(*args, **kwargs)
        workers.append(worker)
        return worker

    monkeypatch.setattr(execution.asyncio, "create_subprocess_exec", track_spawn)
    with TestClient(create_app()) as client:
        for _ in range(2):
            response = client.post(
                "/optimize-portfolio", files={"file": ("returns.csv", CSV)}, data=FORM
            )
            assert response.status_code == 200
        assert len(workers) == 1
        assert workers[0].returncode is None
    assert workers[0].returncode is not None


def test_work_timeout_reaps_initialized_worker(monkeypatch) -> None:
    spawn = asyncio.create_subprocess_exec
    workers = []

    async def slow_work(*args, **kwargs):
        worker = await spawn(
            sys.executable,
            "-c",
            "import time; print('ready', flush=True); input(); time.sleep(30)",
            **kwargs,
        )
        workers.append(worker)
        return worker

    monkeypatch.setattr(execution.asyncio, "create_subprocess_exec", slow_work)
    with TestClient(create_app(Settings(work_timeout=0.05))) as client:
        for _ in range(2):
            response = client.post(
                "/optimize-portfolio", files={"file": ("returns.csv", CSV)}, data=FORM
            )
            assert response.status_code == 503
            assert workers[-1].returncode is not None
        assert len(workers) == 2
