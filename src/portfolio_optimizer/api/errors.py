import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from portfolio_optimizer.application.errors import ServiceError

logger = logging.getLogger(__name__)


async def service_error(request: Request, error: Exception) -> JSONResponse:
    if not isinstance(error, ServiceError):
        return await unexpected_error(request, error)
    logger.info("Request rejected: %s", error.code)
    return JSONResponse(
        status_code=error.status,
        content={"error": {"code": error.code, "message": error.message}},
    )


async def unexpected_error(request: Request, error: Exception) -> JSONResponse:
    logger.error("Unexpected optimization error")
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "Ocurrió un error inesperado."}},
    )
