from pydantic import BaseModel, ConfigDict, FiniteFloat


class OptimizationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    optimal_portfolio: dict[str, FiniteFloat]


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
