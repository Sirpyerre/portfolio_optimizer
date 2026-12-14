"""Measure the API in a Linux container against the release resource targets."""

import argparse
import json
import math
import random
import subprocess
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MIB = 1024**2
BOUNDARY = "portfolio-benchmark"
SAMPLES = 20


def docker(*args: str) -> str:
    return subprocess.check_output(["docker", *args], text=True).strip()


def csv_sample(assets: int, rows: int) -> bytes:
    random_values = random.Random(2026)
    header = "Date," + ",".join(f"ASSET_{index}" for index in range(assets))
    start = date(1980, 1, 1)
    records = [
        f"{start + timedelta(days=index)},"
        + ",".join(random_values.choices(("-.001", "0", ".001"), k=assets))
        for index in range(rows)
    ]
    return ("\n".join([header, *records]) + "\n").encode()


def form_body(sample: bytes) -> bytes:
    return b"".join(
        [
            f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="file"; filename="sample.csv"\r\n'
            "Content-Type: text/csv\r\n\r\n".encode(),
            sample,
            f'\r\n--{BOUNDARY}\r\nContent-Disposition: form-data; name="risk_level"\r\n\r\n1'
            f'\r\n--{BOUNDARY}\r\nContent-Disposition: form-data; name="max_weight"\r\n\r\n0.15'
            f"\r\n--{BOUNDARY}--\r\n".encode(),
        ]
    )


def optimize(url: str, body: bytes) -> tuple[int, dict, float]:
    request = Request(
        f"{url}/optimize-portfolio",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={BOUNDARY}"},
    )
    started = time.perf_counter()
    try:
        with urlopen(request, timeout=30) as response:
            return response.status, json.load(response), time.perf_counter() - started
    except HTTPError as error:
        with error:
            return error.code, json.load(error), time.perf_counter() - started


def wait_until_ready(url: str, timeout: int = 30) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urlopen(f"{url}/health", timeout=1) as response:
                if json.load(response) == {"status": "ok"}:
                    return
        except URLError, TimeoutError, ConnectionError:
            time.sleep(0.2)
    raise RuntimeError("Container did not become ready")


def expected_allocation(
    url: str,
    body: bytes,
    assets: int,
    identifiers: set[str] | None = None,
    *,
    allow_resource_limit: bool = False,
) -> tuple[int, float]:
    status, payload, seconds = optimize(url, body)
    if (
        allow_resource_limit
        and status == 503
        and payload.get("error", {}).get("code") == "resource_limit_exceeded"
    ):
        return status, seconds
    if status != 200 or set(payload) != {"optimal_portfolio"}:
        raise RuntimeError(f"Expected a portfolio response, received HTTP {status}: {payload}")
    weights = payload["optimal_portfolio"]
    if (
        set(weights) != (identifiers or {f"ASSET_{index}" for index in range(assets)})
        or not all(math.isfinite(value) and 0 <= value <= 0.15 for value in weights.values())
        or not math.isclose(sum(weights.values()), 1, rel_tol=0, abs_tol=1e-9)
    ):
        raise RuntimeError("Invalid portfolio weights")
    return status, seconds


def run(image: str, dashboard: bool = False, platform: str = "linux/amd64") -> bool:
    cpu_limit = "0.1" if dashboard else "1"
    samples = 30 if dashboard else SAMPLES
    warmups = 3 if dashboard else 1
    container = docker(
        "run",
        "--detach",
        "--rm",
        "--platform",
        platform,
        "--cpus",
        cpu_limit,
        "--memory",
        "512m",
        "--memory-swap",
        "512m",
        "--publish",
        "127.0.0.1::8080",
        image,
    )
    try:
        url = f"http://{docker('port', container, '8080/tcp')}"
        try:
            wait_until_ready(url, timeout=90 if dashboard else 30)
        except RuntimeError as error:
            raise RuntimeError(f"{error}\n{docker('logs', container)}") from error
        sample = (
            Path("tests/fixtures/assessment_like_returns.csv").read_bytes()
            if dashboard
            else csv_sample(12, 550)
        )
        identifiers = set(sample.decode().splitlines()[0].split(",")[1:])
        reference = form_body(sample)
        largest = form_body(csv_sample(64, 10_000))
        _, first_request = expected_allocation(url, reference, 12, identifiers)
        for _ in range(warmups - 1):
            expected_allocation(url, reference, 12, identifiers)
        timings = sorted(
            expected_allocation(url, reference, 12, identifiers)[1] for _ in range(samples)
        )
        p95 = timings[math.ceil(0.95 * SAMPLES) - 1]
        warm_peak = int(docker("exec", container, "cat", "/sys/fs/cgroup/memory.peak"))
        boundary_status, boundary_seconds = expected_allocation(
            url, largest, 64, allow_resource_limit=dashboard
        )
        peak = int(docker("exec", container, "cat", "/sys/fs/cgroup/memory.peak"))
        file_status, file_error, _ = optimize(url, form_body(b"0" * (4 * MIB + 1)))
        rows_status, rows_error, _ = optimize(url, form_body(csv_sample(12, 10_001)))
        expected_error = "resource_limit_exceeded"
        passed = (
            p95 <= (5 if dashboard else 2)
            and peak <= (400 if dashboard else 384) * MIB
            and file_status == 413
            and rows_status == 422
            and file_error["error"]["code"] == rows_error["error"]["code"] == expected_error
        )
        _, recovery_seconds = expected_allocation(url, reference, 12, identifiers)
        print(
            json.dumps(
                {
                    "image_id": docker("inspect", container, "--format", "{{.Image}}"),
                    "cpu_limit": cpu_limit,
                    "platform": platform,
                    "warm_requests": samples,
                    "first_request_seconds": first_request,
                    "recovery_seconds": recovery_seconds,
                    "p95_seconds": p95,
                    "warm_peak_mib": warm_peak / MIB,
                    "boundary_body_bytes": len(largest),
                    "boundary_seconds": boundary_seconds,
                    "boundary_status": boundary_status,
                    "peak_mib": peak / MIB,
                    "oversized_file_status": file_status,
                    "excess_rows_status": rows_status,
                    "passed": passed,
                },
                indent=2,
            )
        )
        return passed
    finally:
        docker("stop", container)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", default="portfolio-optimizer:local")
    parser.add_argument("--dashboard", action="store_true")
    parser.add_argument("--platform", default="linux/amd64")
    args = parser.parse_args()
    raise SystemExit(0 if run(args.image, args.dashboard, args.platform) else 1)
