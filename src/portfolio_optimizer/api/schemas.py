from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class OptimizationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    optimal_portfolio: dict[str, FiniteFloat] = Field(
        min_length=2,
        description="Pesos decimales por activo, incluidos los pesos cero.",
    )


class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: Literal[
        "duplicate_asset",
        "duplicate_observation",
        "infeasible_constraints",
        "insufficient_data",
        "internal_error",
        "invalid_csv",
        "invalid_numeric_data",
        "invalid_parameters",
        "optimization_failed",
        "resource_limit_exceeded",
        "unsupported_format",
    ]
    message: str


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: ErrorDetail


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"]
