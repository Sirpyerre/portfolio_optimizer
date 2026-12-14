import asyncio
import base64
import json
import os
import sys
from typing import cast

from portfolio_optimizer.application.errors import ServiceError, resource_limit
from portfolio_optimizer.infrastructure.config import Settings


async def run_optimization(
    data: bytes, risk: str, cap: str, settings: Settings
) -> dict[str, float]:
    payload = json.dumps(
        {
            "data": base64.b64encode(data).decode("ascii"),
            "risk": risk,
            "cap": cap,
            "max_rows": settings.max_rows,
            "max_assets": settings.max_assets,
            "timeout": settings.work_timeout,
        }
    ).encode()
    spawn = asyncio.create_task(
        asyncio.create_subprocess_exec(
            sys.executable,
            "-m",
            "portfolio_optimizer.infrastructure.worker",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
            env={
                **os.environ,
                "OPENBLAS_NUM_THREADS": "1",
                "OMP_NUM_THREADS": "1",
                "VECLIB_MAXIMUM_THREADS": "1",
                "MKL_NUM_THREADS": "1",
            },
        )
    )
    process = None
    try:
        async with asyncio.timeout(settings.work_timeout):
            process = await asyncio.shield(spawn)
            output, _ = await process.communicate(payload)
    except TimeoutError as exc:
        raise resource_limit(503) from exc
    finally:
        if process is None:
            try:
                process = await spawn
            except OSError:
                pass
        if process is not None and process.returncode is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass
            await process.communicate()
    if process.returncode != 0:
        raise RuntimeError("Optimization worker exited unexpectedly")
    reply = json.loads(output)
    if "error" in reply:
        raise ServiceError(**reply["error"])
    return cast(dict[str, float], reply["weights"])
