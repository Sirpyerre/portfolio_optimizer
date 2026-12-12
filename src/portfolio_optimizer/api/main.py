import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from portfolio_optimizer.api.errors import service_error, unexpected_error
from portfolio_optimizer.api.routes import router
from portfolio_optimizer.application.errors import ServiceError
from portfolio_optimizer.infrastructure.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.settings = settings or Settings.from_environment()
        app.state.slot = asyncio.Lock()
        yield

    application = FastAPI(title="Portfolio Optimizer", version="0.0.1", lifespan=lifespan)
    application.add_exception_handler(ServiceError, service_error)
    application.add_exception_handler(Exception, unexpected_error)
    application.include_router(router)
    return application


app = create_app()
