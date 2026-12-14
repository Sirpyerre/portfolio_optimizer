import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from starlette.middleware.cors import CORSMiddleware
from starlette.types import ASGIApp

from portfolio_optimizer.api.errors import service_error, unexpected_error
from portfolio_optimizer.api.routes import router
from portfolio_optimizer.application.errors import ServiceError
from portfolio_optimizer.infrastructure.config import Settings
from portfolio_optimizer.infrastructure.execution import OptimizationWorker


def create_app(settings: Settings | None = None) -> ASGIApp:
    configuration = settings or Settings.from_environment()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.settings = configuration
        app.state.slot = asyncio.Lock()
        worker = OptimizationWorker(configuration)
        app.state.worker = worker
        try:
            yield
        finally:
            await worker.close(graceful=True)

    application = FastAPI(
        title="Portfolio Optimizer",
        version="0.0.1",
        description="Estimaciones con retornos históricos para una evaluación técnica. "
        "Los resultados no garantizan rendimientos futuros.",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )

    @application.get("/docs", include_in_schema=False)
    async def docs(request: Request) -> HTMLResponse:
        root = request.scope.get("root_path", "").rstrip("/")
        page = get_swagger_ui_html(
            openapi_url=f"{root}/openapi.json",
            title="Portfolio Optimizer | Documentación interactiva",
        )
        return HTMLResponse(bytes(page.body).decode().replace("<html>", '<html lang="es">', 1))

    application.add_exception_handler(ServiceError, service_error)
    application.add_exception_handler(Exception, unexpected_error)
    application.include_router(router)
    if configuration.cors_allowed_origins:
        return CORSMiddleware(
            application,
            allow_origins=configuration.cors_allowed_origins,
            allow_methods=("POST",),
        )
    return application


app = create_app()
