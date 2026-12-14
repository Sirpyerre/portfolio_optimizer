import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "scripts/check_critical_coverage.py"


@pytest.mark.parametrize(("optimization_lines", "exit_code"), [(80, 0), (79, 1), (None, 1)])
def test_gate_rejects_missing_or_low_component_coverage(
    tmp_path: Path, optimization_lines: int | None, exit_code: int
) -> None:
    files = {}
    for module in (
        "domain/finance",
        "domain/optimization",
        "domain/constraints",
        "application/validation",
        "api/multipart",
        "application/preprocessing",
        "api/routes",
        "api/schemas",
        "api/errors",
    ):
        covered = optimization_lines if module == "domain/optimization" else 100
        if covered is not None:
            files[f"src/portfolio_optimizer/{module}.py"] = {
                "summary": {
                    "covered_lines": covered,
                    "num_statements": 100,
                    "num_branches": 10,
                    "covered_branches": 6,
                }
            }
    report = tmp_path / "coverage.json"
    report.write_text(json.dumps({"files": files}))
    check = subprocess.run(
        [sys.executable, str(GATE), str(report)], capture_output=True, text=True, check=False
    )
    assert check.returncode == exit_code
    assert "finance: 100/100 lines; 6/10 branches" in check.stdout
