from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    app_name: str = "Spec Wise API"
    app_env: str = "development"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    use_mock_db: bool = False

    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_DIR / ".env"), str(REPO_ROOT / ".env")),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        origins = [item.strip() for item in self.cors_origins.split(",") if item.strip()]
        return origins or ["*"]

    @property
    def supabase_key(self) -> str:
        """Prefer service role key on the backend; fall back to anon key if needed."""
        return self.supabase_service_role_key or self.supabase_anon_key

    @property
    def has_supabase_credentials(self) -> bool:
        return (
            bool(self.supabase_url)
            and bool(self.supabase_key)
            and "your-project-ref" not in self.supabase_url
            and "your-supabase-" not in self.supabase_key
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
