from fastapi import APIRouter

from app.api.routes.content import router as content_router
from app.api.routes.health import router as health_router
from app.api.routes.research import router as research_router
from app.api.routes.workspaces import router as workspaces_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["system"])
api_router.include_router(workspaces_router, tags=["workspaces"])
api_router.include_router(content_router)
api_router.include_router(research_router)
