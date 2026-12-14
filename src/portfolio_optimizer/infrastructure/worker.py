import base64
import json
import sys
from typing import Any

from portfolio_optimizer.application.errors import ServiceError
from portfolio_optimizer.application.optimize import optimize_csv


def optimize_request(request: dict[str, Any]) -> dict[str, object]:
    response: dict[str, object]
    try:
        weights = optimize_csv(
            base64.b64decode(request["data"], validate=True),
            request["risk"],
            request["cap"],
            request["max_rows"],
            request["max_assets"],
            request["timeout"],
        )
        response = {"weights": weights}
    except ServiceError as exc:
        response = {"error": {"code": exc.code, "message": exc.message, "status": exc.status}}
    return response


def main() -> None:
    print("ready", flush=True)
    for line in sys.stdin:
        response = optimize_request(json.loads(line))
        print(json.dumps(response, allow_nan=False), flush=True)
        del line, response


if __name__ == "__main__":
    main()
