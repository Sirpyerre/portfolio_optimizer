import json
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(("case", "code"), [("pass", 0), ("low", 1), ("missing", 1)])
def test_gate_rejects_low_or_missing_component(tmp_path: Path, case: str, code: int) -> None:
    from runpy import run_path

    script = "scripts/check_critical_coverage.py"
    checker = run_path(script)
    files = {
        checker["PREFIX"] + component: {"summary": {"covered_lines": 8, "num_statements": 10}}
        for group in checker["GROUPS"].values()
        for component in group
    }
    if case == "low":
        files["src/portfolio_optimizer/domain/finance.py"]["summary"]["covered_lines"] = 7
    if case == "missing":
        del files["src/portfolio_optimizer/domain/finance.py"]
    report = tmp_path / "coverage.json"
    report.write_text(json.dumps({"files": files}))
    result = subprocess.run([sys.executable, script, str(report)], check=False)
    assert result.returncode == code
