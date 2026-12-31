import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.router import api_router
from app.core.errors import register_error_handlers
from app.db.session import engine

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

app = FastAPI(title="Spec Wise API")

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)
app.include_router(api_router, prefix=os.getenv("API_V1_PREFIX", "/api/v1"))


@app.get("/health", tags=["Health"])
def health_check():
    supabase_url = os.getenv("SUPABASE_URL", "").rstrip("/")
    supabase_key = os.getenv("SUPABASE_ANON_KEY", "")

    if engine is None or not supabase_url or "your-project-ref" in supabase_url or not supabase_key:
        return JSONResponse(status_code=503, content={"status": "unavailable"})

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(status_code=503, content={"status": "unavailable"})

    try:
        res = httpx.get(
            f"{supabase_url}/auth/v1/health",
            headers={"apikey": supabase_key},
            timeout=5.0,
        )
        if res.status_code >= 500:
            return JSONResponse(status_code=503, content={"status": "unavailable"})
    except httpx.RequestError:
        return JSONResponse(status_code=503, content={"status": "unavailable"})

    return {"status": "ok"}