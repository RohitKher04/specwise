from dataclasses import dataclass
from typing import Optional
import uuid

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.core.supabase_auth import verify_access_token
from app.db.session import get_db
from app.repositories import profile_repository

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class CurrentUser:
    id: str
    email: str
    display_name: str
    role: str
    access_token: str

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Optional[CurrentUser]:
    if credentials is None or not credentials.credentials.strip():
        return None

    token = credentials.credentials.strip()
    user_id, email = verify_access_token(token)
    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError as exc:
        raise APIError(401, "unauthorized", "Invalid user identifier in token.") from exc

    profile = profile_repository.get_by_id(db, user_uuid)
    if profile is None:
        raise APIError(404, "not_found", "User profile not found.")

    return CurrentUser(
        id=str(profile.id),
        email=email,
        display_name=profile.display_name,
        role=profile.role,
        access_token=token,
    )


def get_current_user(
    user: Optional[CurrentUser] = Depends(get_optional_user),
) -> CurrentUser:
    if user is None:
        raise APIError(401, "unauthorized", "Authentication required.")
    return user



def require_admin(
    user: CurrentUser = Depends(get_current_user),
) -> CurrentUser:
    if not user.is_admin:
        raise APIError(403, "forbidden", "Admin access required.")
    return user