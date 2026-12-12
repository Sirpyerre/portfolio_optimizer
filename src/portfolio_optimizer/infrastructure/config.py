import math
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    max_file_bytes: int = 4 * 1024**2
    max_body_bytes: int = 5 * 1024**2
    max_rows: int = 10_000
    max_assets: int = 64
    receive_timeout: float = 10
    work_timeout: float = 5
    port: int = 8000

    def __post_init__(self) -> None:
        if (
            not 0 < self.max_file_bytes < self.max_body_bytes
            or self.max_rows < 2
            or self.max_assets < 2
            or not 1 <= self.port <= 65535
            or not all(
                math.isfinite(t) and t > 0 for t in (self.receive_timeout, self.work_timeout)
            )
        ):
            raise ValueError("Invalid service configuration")

    @classmethod
    def from_environment(cls) -> Settings:
        defaults = cls()
        return cls(
            max_file_bytes=int(os.getenv("MAX_FILE_BYTES", defaults.max_file_bytes)),
            max_body_bytes=int(os.getenv("MAX_BODY_BYTES", defaults.max_body_bytes)),
            max_rows=int(os.getenv("MAX_ROWS", defaults.max_rows)),
            max_assets=int(os.getenv("MAX_ASSETS", defaults.max_assets)),
            receive_timeout=float(os.getenv("RECEIVE_TIMEOUT_SECONDS", defaults.receive_timeout)),
            work_timeout=float(os.getenv("WORK_TIMEOUT_SECONDS", defaults.work_timeout)),
            port=int(os.getenv("PORT", defaults.port)),
        )
