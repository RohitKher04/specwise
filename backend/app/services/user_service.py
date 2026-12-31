import uuid

from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.core.security import CurrentUser
from app.repositories import profile_repository
from app.schemas.auth import ProfileResponse, ProfileUpdateRequest


def get_profile(current_user: CurrentUser) -> ProfileResponse:
    return ProfileResponse(
        id=current_user.id,
        email=current_user.email,
        display_name=current_user.display_name,
        role=current_user.role,  # type: ignore[arg-type]
    )


def update_profile(
    db: Session, current_user: CurrentUser, payload: ProfileUpdateRequest
) -> ProfileResponse:
    profile = profile_repository.get_by_id(db, uuid.UUID(current_user.id))
    if profile is None:
        raise APIError(404, "not_found", "User profile not found.")

    updated = profile_repository.update_display_name(db, profile, payload.display_name)
    return ProfileResponse(
        id=str(updated.id),
        email=current_user.email,
        display_name=updated.display_name,
        role=updated.role,  # type: ignore[arg-type]
    )