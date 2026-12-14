import asyncio
import base64
import json
import os
import sys
from typing import cast

from portfolio_optimizer.application.errors import ServiceError, resource_limit
from portfolio_optimizer.infrastructure.config import Settings


class OptimizationWorker:
    """Reuse one isolated process; callers serialize access to its pipes."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.process: asyncio.subprocess.Process | None = None

    async def _start(self) -> asyncio.subprocess.Process:
        spawn = asyncio.create_task(
            asyncio.create_subprocess_exec(
                sys.executable,
                "-m",
                "portfolio_optimizer.infrastructure.worker",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                # JSON can expand asset identifiers through escaping.
                limit=6 * self.settings.max_file_bytes + 40 * self.settings.max_assets + 4096,
                env={
                    **os.environ,
                    "OPENBLAS_NUM_THREADS": "1",
                    "OMP_NUM_THREADS": "1",
                    "VECLIB_MAXIMUM_THREADS": "1",
                    "MKL_NUM_THREADS": "1",
                },
            )
        )
        try:
            async with asyncio.timeout(self.settings.worker_startup_timeout):
                self.process = await asyncio.shield(spawn)
                assert self.process.stdout is not None
                if await self.process.stdout.readline() != b"ready\n":
                    raise RuntimeError("Optimization worker failed to initialize")
                return self.process
        except Exception, asyncio.CancelledError:
            if self.process is None and not spawn.cancelled():
                try:
                    self.process = await spawn
                except OSError:
                    pass
            await self.close()
            raise

    async def close(self, *, graceful: bool = False) -> None:
        process, self.process = self.process, None
        if process is not None:
            if graceful and process.returncode is None and process.stdin is not None:
                process.stdin.close()
                try:
                    async with asyncio.timeout(2):
                        await process.wait()
                except TimeoutError:
                    pass
            if process.returncode is None:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
            await process.communicate()

    async def run(self, data: bytes, risk: str, cap: str) -> dict[str, float]:
        payload = json.dumps(
            {
                "data": base64.b64encode(data).decode("ascii"),
                "risk": risk,
                "cap": cap,
                "max_rows": self.settings.max_rows,
                "max_assets": self.settings.max_assets,
                "timeout": self.settings.work_timeout,
            }
        ).encode()
        try:
            if self.process is None or self.process.returncode is not None:
                await self.close()
                process = await self._start()
            else:
                process = self.process
            assert process.stdin is not None and process.stdout is not None
            async with asyncio.timeout(self.settings.work_timeout):
                process.stdin.write(payload + b"\n")
                await process.stdin.drain()
                output = await process.stdout.readline()
                if not output:
                    raise RuntimeError("Optimization worker exited unexpectedly")
                reply = json.loads(output)
        except (Exception, asyncio.CancelledError) as exc:
            await self.close()
            if isinstance(exc, TimeoutError):
                raise resource_limit(503) from exc
            raise

        if "error" in reply:
            raise ServiceError(**reply["error"])
        return cast(dict[str, float], reply["weights"])
