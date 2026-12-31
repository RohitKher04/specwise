from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def _clean_name(value: str) -> str:
    cleaned = value.strip()
    if not 2 <= len(cleaned) <= 120:
        raise ValueError("Display name must be 2 to 120 characters.")
    return cleaned


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str

    @field_validator("email", mode="before")
    @classmethod
    def check_email(cls, v: object) -> object:
        return v.strip().lower() if isinstance(v, str) else v

    @field_validator("display_name")
    @classmethod
    def check_name(cls, v: str) -> str:
        return _clean_name(v)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email", mode="before")
    @classmethod
    def check_email(cls, v: object) -> object:
        return v.strip().lower() if isinstance(v, str) else v


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class ProfileResponse(BaseModel):
    id: str
    email: EmailStr
    display_name: str
    role: Literal["user", "admin"]


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
    profile: ProfileResponse


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int


class ProfileUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")  # Blocks role/id/email edits with 422
    display_name: str

    @field_validator("display_name")
    @classmethod
    def check_name(cls, v: str) -> str:
        return _clean_name(v)