import json
import sys
from pathlib import Path

PREFIX = "src/portfolio_optimizer/"
GROUPS = {
    "finance": ["domain/finance.py"],
    "optimization": ["domain/optimization.py"],
    "constraints": ["domain/constraints.py"],
    "input_validation": ["application/validation.py", "api/multipart.py"],
    "preprocessing": ["application/preprocessing.py"],
    "api_contract": ["api/routes.py", "api/schemas.py", "api/errors.py"],
}


def check(path: Path) -> int:
    files = json.loads(path.read_text())["files"]
    passed = True
    for group, components in GROUPS.items():
        missing = [name for name in components if PREFIX + name not in files]
        if missing:
            print(f"{group}: missing coverage for {', '.join(missing)}")
            passed = False
            continue
        summaries = [files[PREFIX + name]["summary"] for name in components]
        lines = sum(item["num_statements"] for item in summaries)
        covered = sum(item["covered_lines"] for item in summaries)
        branches = sum(item.get("num_branches", 0) for item in summaries)
        covered_branches = sum(item.get("covered_branches", 0) for item in summaries)
        branch_report = f"{covered_branches}/{branches}" if branches else "n/a"
        print(f"{group}: {covered}/{lines} lines; {branch_report} branches")
        passed = passed and lines > 0 and 100 * covered >= 80 * lines
    return 0 if passed else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: check_critical_coverage.py COVERAGE_JSON")
    sys.exit(check(Path(sys.argv[1])))
