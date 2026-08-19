import logging
import re
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.request_context import reset_request_id, set_request_id
from app.db.database import Database
from app.services.content import ContentAgent, ContentProvider, UnconfiguredContentProvider
from app.services.research import ResearchAgent, ResearchProvider, UnconfiguredResearchProvider
from app.services.seo import SeoAgent, SeoStrategyProvider, UnconfiguredSeoStrategyProvider
from app.services.strategy import StrategyProvider, UnconfiguredStrategyProvider

logger = logging.getLogger(__name__)
_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def _request_id(value: str | None) -> str:
    if value and _REQUEST_ID_PATTERN.fullmatch(value):
        return value
    return str(uuid4())


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("application_started")
    if app.state.initialize_schema_for_tests:
        await app.state.database.create_schema_for_tests()
    yield
    if app.state.database is not None:
        await app.state.database.dispose()
    logger.info("application_stopped")


def create_app(
    *,
    database_url: str | None = None,
    initialize_schema_for_tests: bool = False,
    strategy_provider: StrategyProvider | None = None,
    seo_strategy_provider: SeoStrategyProvider | None = None,
    content_provider: ContentProvider | None = None,
    research_provider: ResearchProvider | None = None,
    auth_secret: str | None = None,
) -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Digital Growth OS API",
        version="0.1.0",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        docs_url=f"{settings.api_v1_prefix}/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    configured_database_url = database_url or settings.database_url
    app.state.database = Database(configured_database_url) if configured_database_url else None
    app.state.initialize_schema_for_tests = initialize_schema_for_tests
    app.state.strategy_provider = strategy_provider or UnconfiguredStrategyProvider()
    app.state.seo_agent = SeoAgent(
        seo_strategy_provider or UnconfiguredSeoStrategyProvider()
    )
    app.state.content_agent = ContentAgent(content_provider or UnconfiguredContentProvider())
    app.state.research_agent = ResearchAgent(research_provider or UnconfiguredResearchProvider())
    app.state.auth_secret = auth_secret if auth_secret is not None else settings.auth_secret
    if settings.cors_allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_allowed_origins,
            allow_credentials=False,
            allow_methods=["GET", "POST", "PUT"],
            allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
            expose_headers=["X-Request-ID"],
        )
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.middleware("http")
    async def add_request_context(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = _request_id(request.headers.get("X-Request-ID"))
        token = set_request_id(request_id)
        try:
            response = await call_next(request)
        finally:
            reset_request_id(token)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    return app


app = create_app()
