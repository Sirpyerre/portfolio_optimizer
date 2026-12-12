import base64
import json
import sys

from portfolio_optimizer.application.errors import ServiceError
from portfolio_optimizer.application.optimize import optimize_csv


def main() -> None:
    request = json.load(sys.stdin)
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
    json.dump(response, sys.stdout, allow_nan=False)


if __name__ == "__main__":
    main()
