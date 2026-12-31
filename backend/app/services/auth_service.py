import uuid

from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.core.supabase_auth import (
    login_user,
    logout_user,
    refresh_user_session,
    register_user,
)
from app.repositories import profile_repository
from app.schemas.auth import LoginRequest, LoginResponse, ProfileResponse, RefreshRequest, RegisterRequest, TokenResponse


def register(payload: RegisterRequest) -> dict[str, str]:
    register_user(payload.email, payload.password, payload.display_name)
    return {"message": "Registration received. Please verify your email before logging in."}


def login(db: Session, payload: LoginRequest) -> LoginResponse:
    tokens = login_user(payload.email.strip().lower(), payload.password)
    profile = profile_repository.get_by_id(db, uuid.UUID(tokens["user_id"]))
    if profile is None:
        raise APIError(404, "not_found", "User profile not found.")

    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        expires_in=tokens["expires_in"],
        profile=ProfileResponse(
            id=str(profile.id),
            email=tokens["email"],
            display_name=profile.display_name,
            role=profile.role,  # type: ignore[arg-type]
        ),
    )


def refresh(payload: RefreshRequest) -> TokenResponse:
    tokens = refresh_user_session(payload.refresh_token)
    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        expires_in=tokens["expires_in"],
    )


def logout(access_token: str) -> None:
    logout_user(access_token)