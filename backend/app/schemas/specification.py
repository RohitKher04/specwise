from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SpecificationBase(BaseModel):
    spec_group: str = Field(default="General", min_length=1, max_length=100, examples=["Display"])
    spec_key: str = Field(..., min_length=1, max_length=120, examples=["Screen Size"])
    spec_value: str = Field(..., min_length=1, max_length=2000, examples=["6.3"])
    unit: Optional[str] = Field(default=None, max_length=40, examples=["inches"])
    display_order: int = Field(default=0, ge=0)


class SpecificationCreate(SpecificationBase):
    pass


class SpecificationUpdate(BaseModel):
    spec_group: Optional[str] = Field(default=None, min_length=1, max_length=100)
    spec_key: Optional[str] = Field(default=None, min_length=1, max_length=120)
    spec_value: Optional[str] = Field(default=None, min_length=1, max_length=2000)
    unit: Optional[str] = Field(default=None, max_length=40)
    display_order: Optional[int] = Field(default=None, ge=0)


class SpecificationBulkRequest(BaseModel):
    specifications: List[SpecificationCreate] = Field(..., min_length=1, max_length=100)


class SpecificationOut(SpecificationBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    created_at: datetime
    updated_at: datetime


class SpecificationGroupOut(BaseModel):
    spec_group: str
    items: List[SpecificationOut]
