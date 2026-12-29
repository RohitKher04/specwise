from pathlib import Path
import sys

# Allow running both `uvicorn main:app` (from backend/) and `uvicorn backend.main:app` (from repo root).
_BACKEND_DIR = str(Path(__file__).resolve().parent)
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Spec Wise backend API. Currently includes Feature 1: "
            "Product Discovery & Catalog (categories, products, search, "
            "filtering/sorting, and specifications)."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)

    @application.get("/", tags=["Health"])
    def root() -> dict:
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
        }

    @application.get("/health", tags=["Health"])
    def health_check() -> dict:
        return {
            "status": "ok",
            "environment": settings.app_env,
            "mode": "mock" if settings.use_mock_db else "supabase",
            "supabase_configured": settings.has_supabase_credentials,
        }

    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
