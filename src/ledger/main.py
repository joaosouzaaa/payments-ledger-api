from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from ledger.api.errors import register_error_handlers
from ledger.api.v1 import accounts_router, audit_logs_router, transactions_router
from ledger.config import get_settings
from ledger.db.session import dispose_engine
from ledger.observability.configure_logging import configure_logging
from ledger.observability.request_context_middleware import RequestContextMiddleware


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await dispose_engine()


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_format)

    app = FastAPI(title="Payments Ledger API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)
    app.include_router(accounts_router.router, prefix="/api/v1")
    app.include_router(transactions_router.router, prefix="/api/v1")
    app.include_router(audit_logs_router.router, prefix="/api/v1")
    return app


app = create_app()
