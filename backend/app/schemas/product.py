from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.utils import normalize_slug, validate_http_url
from app.schemas.category import CategorySummary


class ProductCreate(BaseModel):
    category_id: UUID
    name: str = Field(..., min_length=1, max_length=220, examples=["Apple iPhone 16 Pro"])
    slug: str = Field(..., min_length=1, max_length=240, examples=["apple-iphone-16-pro"])
    brand: str = Field(..., min_length=1, max_length=120, examples=["Apple"])
    description: str = Field(..., min_length=1, max_length=5000)
    image_url: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("name", "brand", "description")
    @classmethod
    def strip_required_text(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Field must not be blank.")
        return cleaned

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        return normalize_slug(v)

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_http_url(v)


class ProductUpdate(BaseModel):
    category_id: Optional[UUID] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=220)
    slug: Optional[str] = Field(default=None, min_length=1, max_length=240)
    brand: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, min_length=1, max_length=5000)
    image_url: Optional[str] = Field(default=None, max_length=1000)
    is_active: Optional[bool] = None

    @field_validator("name", "brand", "description")
    @classmethod
    def strip_optional_text(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Field must not be blank.")
        return cleaned

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return normalize_slug(v)

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, v: Optional[str]) -> Optional[str]:
        return validate_http_url(v)


class ProductSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    brand: str
    category_id: UUID
    image_url: Optional[str] = None


class ProductDetailOut(ProductSummaryOut):
    description: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    category: CategorySummary
