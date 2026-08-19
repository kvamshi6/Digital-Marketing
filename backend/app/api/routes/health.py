from fastapi import APIRouter, Response, status
from pydantic import BaseModel

from app.core.config import Settings, get_settings

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str


class ReadinessResponse(HealthResponse):
    database_configured: bool


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        service=settings.service_name,
        environment=settings.environment,
    )


@router.get("/readiness", response_model=ReadinessResponse)
async def readiness(response: Response) -> ReadinessResponse:
    settings: Settings = get_settings()
    database_configured = settings.database_url is not None
    if not database_configured:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return ReadinessResponse(
        status="ready" if database_configured else "not_ready",
        service=settings.service_name,
        environment=settings.environment,
        database_configured=database_configured,
    )
