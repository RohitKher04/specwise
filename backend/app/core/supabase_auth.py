import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import AuthApiError, AuthError, Client, create_client

from app.core.errors import APIError

load_dotenv(Path(__file__).resolve().parents[3] / ".env")


def _supabase_keys() -> tuple[str, str, str]:
    url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    anon_key = os.getenv("SUPABASE_ANON_KEY", "").strip()
    service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not url or "your-project-ref" in url or not anon_key or not service_key:
        raise APIError(503, "service_unavailable", "Authentication service is not configured.")
    return url, anon_key, service_key


def _anon_client() -> Client:
    url, anon_key, _ = _supabase_keys()
    return create_client(url, anon_key)


def _admin_client() -> Client:
    url, _, service_key = _supabase_keys()
    return create_client(url, service_key)


def register_user(email: str, password: str, display_name: str) -> None:
    try:
        _anon_client().auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {"data": {"display_name": display_name}},
            }
        )
    except AuthApiError as exc:
        msg = (exc.message or "").lower()
        code = (exc.code or "").lower()
        if exc.status == 429 or "rate limit" in msg:
            raise APIError(429, "rate_limited", "Too many registration attempts. Try again later.") from exc
        if code == "user_already_exists" or "already registered" in msg or "already exists" in msg:
            # Avoid account enumeration: behave the same as a new registration
            return
        if exc.status in (400, 422):
            raise APIError(422, "validation_error", exc.message or "Invalid registration data.") from exc
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc
    except (AuthError, Exception) as exc:
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc


def login_user(email: str, password: str) -> dict:
    try:
        res = _anon_client().auth.sign_in_with_password({"email": email, "password": password})
    except AuthApiError as exc:
        if exc.status == 429 or "rate limit" in (exc.message or "").lower():
            raise APIError(429, "rate_limited", "Too many login attempts. Try again later.") from exc
        if exc.status in (400, 401):
            raise APIError(401, "unauthorized", "Invalid email or password, or email not verified.") from exc
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc
    except Exception as exc:
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc

    session = getattr(res, "session", None)
    user = getattr(res, "user", None)
    if not session or not user or not getattr(user, "email_confirmed_at", None):
        raise APIError(401, "unauthorized", "Invalid email or password, or email not verified.")

    return {
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
        "expires_in": int(session.expires_in or 3600),
        "user_id": str(user.id),
        "email": str(user.email or email),
    }


def refresh_user_session(refresh_token: str) -> dict:
    try:
        res = _anon_client().auth.refresh_session(refresh_token)
    except AuthApiError as exc:
        if exc.status == 429:
            raise APIError(429, "rate_limited", "Too many refresh attempts. Try again later.") from exc
        if exc.status in (400, 401, 403):
            raise APIError(401, "unauthorized", "Invalid or revoked refresh token.") from exc
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc
    except Exception as exc:
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc

    session = getattr(res, "session", None)
    if not session:
        raise APIError(401, "unauthorized", "Invalid or revoked refresh token.")

    return {
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
        "expires_in": int(session.expires_in or 3600),
    }


def logout_user(access_token: str) -> None:
    try:
        _admin_client().auth.admin.sign_out(access_token)
    except AuthApiError as exc:
        if exc.status in (401, 403):
            raise APIError(401, "unauthorized", "Invalid or expired authentication token.") from exc
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc
    except Exception as exc:
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc


def verify_access_token(token: str) -> tuple[str, str]:
    """Verify JWT with Supabase Auth and return (user_id, email)."""
    try:
        res = _anon_client().auth.get_user(token)
    except AuthApiError as exc:
        if exc.status >= 500:
            raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc
        raise APIError(401, "unauthorized", "Invalid or expired authentication token.") from exc
    except AuthError as exc:
        raise APIError(401, "unauthorized", "Invalid or expired authentication token.") from exc
    except Exception as exc:
        raise APIError(503, "service_unavailable", "Authentication provider unavailable.") from exc

    user = getattr(res, "user", None)
    expected_aud = os.getenv("SUPABASE_JWT_AUDIENCE", "authenticated").strip()
    user_aud = getattr(user, "aud", None) if user else None
    if not user or not getattr(user, "id", None) or (expected_aud and user_aud and user_aud != expected_aud):
        raise APIError(401, "unauthorized", "Invalid or expired authentication token.")

    return str(user.id), str(getattr(user, "email", "") or "")