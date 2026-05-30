from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import PMPException


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup & shutdown events."""
    # Startup: bisa diisi koneksi redis, init cache, dll
    print(f"🚀 {settings.app_name} v{settings.app_version} starting...")
    yield
    # Shutdown
    print(f"👋 {settings.app_name} shutting down...")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="""
## PMP Horizon — Performance Management Plant

Backend API untuk sistem manajemen performa operasional PT Pindad.

### Modul Utama:
- **Auth** — JWT authentication
- **Users** — manajemen user, divisi, jabatan
- **Work Cards** — task management berbasis SLA & KPI
- **KPI Management** — indikator, target, scoring, dashboard
- **Dependency Engine** — execution graph dengan topological sort
- *(Coming soon: RKAP, Lifecycle, Approval, Arbitration, Workload)*
        """,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Global exception handler untuk PMPException
    @app.exception_handler(PMPException)
    async def pmp_exception_handler(request: Request, exc: PMPException):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.message},
        )

    # Routers
    app.include_router(api_router)

    # Health check
    @app.get("/health", tags=["System"])
    async def health():
        return {"status": "ok", "app": settings.app_name, "version": settings.app_version}

    return app


app = create_app()
