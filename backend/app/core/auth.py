from dataclasses import dataclass
from typing import Optional

from fastapi import Depends, Header

from app.core.config import get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.db.supabase_client import get_supabase_client


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    role: str = "user"
    email: Optional[str] = None

    @property
    def is_admin(self) -> bool:
        return self.role.lower() == "admin"


def get_optional_user(
    authorization: Optional[str] = Header(default=None),
) -> Optional[AuthenticatedUser]:
    """Resolve the current user from a Bearer token, or None for anonymous requests.

    Uses Supabase Auth when configured. Replace or delegate this dependency
    when Rohit's auth module is merged.
    """
    if not authorization:
        return None

    parts = authorization.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise UnauthorizedError("Invalid Authorization header format. Expected 'Bearer <token>'.")

    token = parts[1].strip()
    settings = get_settings()
    if settings.use_mock_db or not settings.has_supabase_credentials:
        raise UnauthorizedError(
            "Authentication is not configured in mock mode. Connect Supabase Auth or Rohit's auth module."
        )

    try:
        client = get_supabase_client()
        response = client.auth.get_user(token)
    except Exception as exc:
        raise UnauthorizedError("Invalid or expired authentication token.") from exc

    user = getattr(response, "user", None)
    if user is None:
        raise UnauthorizedError("Invalid or expired authentication token.")

    app_metadata = getattr(user, "app_metadata", None) or {}
    role = str(app_metadata.get("role") or "user")
    return AuthenticatedUser(
        id=str(user.id),
        role=role,
        email=getattr(user, "email", None),
    )


def require_admin(
    user: Optional[AuthenticatedUser] = Depends(get_optional_user),
) -> AuthenticatedUser:
    """Require an authenticated admin user (401 if missing/invalid, 403 if non-admin)."""
    if user is None:
        raise UnauthorizedError("Authentication required.")
    if not user.is_admin:
        raise ForbiddenError("Admin access required.")
    return user
