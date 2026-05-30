from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router, div_router, pos_router
from app.api.v1.endpoints.work_cards import router as work_cards_router
from app.api.v1.endpoints.kpi import router as kpi_router
from app.api.v1.endpoints.dependencies import router as deps_router
from app.api.v1.endpoints.rkap import router as rkap_router
from app.api.v1.endpoints.imports import router as imports_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(div_router)
api_router.include_router(pos_router)
api_router.include_router(work_cards_router)
api_router.include_router(kpi_router)
api_router.include_router(deps_router)
api_router.include_router(rkap_router)
api_router.include_router(imports_router)
