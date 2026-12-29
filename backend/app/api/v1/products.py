from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_product_service
from app.core.auth import AuthenticatedUser, get_optional_user, require_admin
from app.core.exceptions import ForbiddenError
from app.schemas.common import PaginatedResponse
from app.schemas.product import (
    ProductCreate,
    ProductDetailOut,
    ProductSummaryOut,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=PaginatedResponse[ProductSummaryOut], summary="List products")
def list_products(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    include_inactive: bool = Query(default=False, description="Include inactive products (admin only)."),
    user: Optional[AuthenticatedUser] = Depends(get_optional_user),
    service: ProductService = Depends(get_product_service),
) -> dict:
    if include_inactive and (user is None or not user.is_admin):
        raise ForbiddenError("Admin access required to include inactive products.")
    return service.list_products(
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.get("/{product_id}", response_model=ProductDetailOut, summary="Read product details")
def get_product(
    product_id: UUID,
    user: Optional[AuthenticatedUser] = Depends(get_optional_user),
    service: ProductService = Depends(get_product_service),
) -> dict:
    is_admin = bool(user and user.is_admin)
    return service.get_product_detail(str(product_id), is_admin=is_admin)


@router.post(
    "",
    response_model=ProductDetailOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create product",
)
def create_product(
    payload: ProductCreate,
    _admin: AuthenticatedUser = Depends(require_admin),
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.create_product(payload)


@router.patch("/{id}", response_model=ProductDetailOut, summary="Edit or archive product")
def update_product(
    id: UUID,
    payload: ProductUpdate,
    _admin: AuthenticatedUser = Depends(require_admin),
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.update_product(str(id), payload)
