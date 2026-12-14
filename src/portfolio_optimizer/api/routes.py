import asyncio
from typing import Any

from fastapi import APIRouter, Request

from portfolio_optimizer.api.multipart import receive_upload
from portfolio_optimizer.api.schemas import ErrorResponse, HealthResponse, OptimizationResult
from portfolio_optimizer.application.errors import resource_limit
from portfolio_optimizer.application.validation import parse_parameters
from portfolio_optimizer.infrastructure.config import Settings
from portfolio_optimizer.infrastructure.execution import OptimizationWorker

router = APIRouter()
ERRORS: dict[int | str, dict[str, Any]] = {
    400: {"model": ErrorResponse, "description": "Parámetros inválidos."},
    413: {"model": ErrorResponse, "description": "Tamaño de carga excedido."},
    415: {"model": ErrorResponse, "description": "Formato no admitido."},
    422: {"model": ErrorResponse, "description": "Datos inválidos o restricciones inviables."},
    500: {"model": ErrorResponse, "description": "Fallo de optimización o error interno."},
    503: {"model": ErrorResponse, "description": "Capacidad o plazo de ejecución excedido."},
}


@router.post(
    "/optimize-portfolio",
    operation_id="optimizePortfolio",
    summary="Optimizar una cartera",
    description="Maximiza el retorno esperado bajo los topes de volatilidad anualizada "
    "y peso por activo.",
    response_model=OptimizationResult,
    responses={
        200: {
            "description": "Optimización verificada.",
            "content": {
                "application/json": {
                    "example": {"optimal_portfolio": {"ASSET_A": 0.5, "ASSET_B": 0.5}}
                }
            },
        },
        **ERRORS,
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["file", "risk_level", "max_weight"],
                        "additionalProperties": False,
                        "properties": {
                            "file": {
                                "type": "string",
                                "format": "binary",
                                "description": "CSV UTF-8 con fechas ISO y retornos diarios decimales.",
                            },
                            "risk_level": {
                                "type": "number",
                                "minimum": 0,
                                "description": "Volatilidad anualizada máxima en decimal. 0.15 equivale a 15 %.",
                            },
                            "max_weight": {
                                "type": "number",
                                "exclusiveMinimum": 0,
                                "maximum": 1,
                                "description": "Peso máximo por activo.",
                            },
                        },
                    },
                }
            },
        }
    },
)
async def optimize_portfolio(request: Request) -> OptimizationResult:
    settings: Settings = request.app.state.settings
    slot: asyncio.Lock = request.app.state.slot
    if slot.locked():
        raise resource_limit(503)
    async with slot:
        upload = await receive_upload(request, settings)
        parse_parameters(upload.risk, upload.cap)
        worker: OptimizationWorker = request.app.state.worker
        weights = await worker.run(upload.file, upload.risk, upload.cap)
    return OptimizationResult(optimal_portfolio=weights)


@router.get(
    "/health",
    operation_id="getHealth",
    summary="Comprobar la salud del servicio",
    response_description="Servicio disponible.",
)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")
