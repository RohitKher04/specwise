from functools import lru_cache

from supabase import Client, create_client

from app.core.config import get_settings
from app.core.exceptions import ConfigurationError


@lru_cache(maxsize=1)
def get_supabase_client() -> Client:
    """Create and cache the Supabase client from environment configuration."""
    settings = get_settings()
    if not settings.has_supabase_credentials:
        raise ConfigurationError(
            "Supabase is not configured. Copy .env.example to .env and set "
            "SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY (or set USE_MOCK_DB=true "
            "for local development without Supabase)."
        )
    return create_client(settings.supabase_url, settings.supabase_key)
