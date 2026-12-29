from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.category import CategorySummary
from app.schemas.specification import SpecificationGroupOut, SpecificationOut


class ProductSortBy(str, Enum):
    NEWEST = "newest"
    OLDEST = "oldest"
    NAME_ASC = "name_asc"
    NAME_DESC = "name_desc"
    BRAND_ASC = "brand_asc"
    BRAND_DESC = "brand_desc"


class ProductBase(BaseModel):
    category_id: UUID
    name: str = Field(..., min_length=1, max_length=220, examples=["Apple iPhone 16 Pro"])
    slug: Optional[str] = Field(
        default=None,
        max_length=240,
        description="Auto-generated from name if omitted.",
        examples=["apple-iphone-16-pro"],
    )
    brand: str = Field(..., min_length=1, max_length=120, examples=["Apple"])
    model_number: Optional[str] = Field(default=None, max_length=120, examples=["A3293"])
    description: Optional[str] = Field(default=None, max_length=5000)
    image_url: Optional[str] = Field(default=None, max_length=1000)
    gallery_urls: List[str] = Field(default_factory=list)
    is_featured: bool = False
    is_active: bool = True


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    category_id: Optional[UUID] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=220)
    slug: Optional[str] = Field(default=None, min_length=1, max_length=240)
    brand: Optional[str] = Field(default=None, min_length=1, max_length=120)
    model_number: Optional[str] = Field(default=None, max_length=120)
    description: Optional[str] = Field(default=None, max_length=5000)
    image_url: Optional[str] = Field(default=None, max_length=1000)
    gallery_urls: Optional[List[str]] = None
    is_featured: Optional[bool] = None
    is_active: Optional[bool] = None


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    created_at: datetime
    updated_at: datetime
    category: Optional[CategorySummary] = None


class ProductDetailOut(ProductOut):
    specifications: List[SpecificationOut] = Field(default_factory=list)
    grouped_specifications: List[SpecificationGroupOut] = Field(default_factory=list)


class ProductFilterOptions(BaseModel):
    brands: List[str]
    spec_facets: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Available specification keys and their distinct values for filter UI.",
    )
