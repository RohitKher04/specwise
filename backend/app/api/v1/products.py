from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_product_service
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.product import (
    ProductCreate,
    ProductDetailOut,
    ProductFilterOptions,
    ProductOut,
    ProductSortBy,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


# NOTE: Static routes MUST stay above `/{product_id_or_slug}` so FastAPI matches them first.


@router.get("/featured", response_model=List[ProductOut], summary="List featured products for home page")
def list_featured_products(
    limit: int = Query(default=8, ge=1, le=50),
    service: ProductService = Depends(get_product_service),
) -> List[dict]:
    return service.list_featured_products(limit=limit)


@router.get("/brands", response_model=List[str], summary="List distinct product brands")
def list_brands(
    category: Optional[str] = Query(default=None, description="Category slug or UUID."),
    include_inactive: bool = Query(default=False),
    service: ProductService = Depends(get_product_service),
) -> List[str]:
    return service.list_brands(category=category, include_inactive=include_inactive)


@router.get("/filters", response_model=ProductFilterOptions, summary="Get available filter options")
def get_filter_options(
    category: Optional[str] = Query(default=None, description="Category slug or UUID."),
    include_inactive: bool = Query(default=False),
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.get_filter_options(category=category, include_inactive=include_inactive)


@router.get("/search", response_model=PaginatedResponse[ProductOut], summary="Search products by keyword")
def search_products(
    q: str = Query(..., min_length=1, max_length=200, description="Search query (name, brand, model, description)."),
    category: Optional[str] = Query(default=None, description="Filter by category slug or UUID."),
    brand: Optional[str] = Query(default=None, description="Filter by brand (comma-separated for multiple)."),
    spec_key: Optional[str] = Query(default=None, description="Filter by specification key (e.g., RAM)."),
    spec_value: Optional[str] = Query(default=None, description="Filter by specification value (e.g., 16)."),
    is_featured: Optional[bool] = Query(default=None),
    sort_by: ProductSortBy = Query(default=ProductSortBy.NEWEST),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.list_products(
        q=q,
        category=category,
        brand=brand,
        spec_key=spec_key,
        spec_value=spec_value,
        is_featured=is_featured,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )


@router.get("", response_model=PaginatedResponse[ProductOut], summary="List products with filters & sorting")
def list_products(
    q: Optional[str] = Query(default=None, max_length=200, description="Optional keyword search."),
    category: Optional[str] = Query(default=None, description="Filter by category slug or UUID."),
    brand: Optional[str] = Query(default=None, description="Filter by brand (comma-separated for multiple)."),
    spec_key: Optional[str] = Query(default=None, description="Filter by specification key (e.g., RAM)."),
    spec_value: Optional[str] = Query(default=None, description="Filter by specification value (e.g., 16)."),
    is_featured: Optional[bool] = Query(default=None),
    include_inactive: bool = Query(default=False),
    sort_by: ProductSortBy = Query(default=ProductSortBy.NEWEST),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.list_products(
        q=q,
        category=category,
        brand=brand,
        spec_key=spec_key,
        spec_value=spec_value,
        is_featured=is_featured,
        include_inactive=include_inactive,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{product_id_or_slug}",
    response_model=ProductDetailOut,
    summary="Get product details with specifications",
)
def get_product_detail(
    product_id_or_slug: str,
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.get_product_detail(product_id_or_slug)


@router.post(
    "",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product",
)
def create_product(
    payload: ProductCreate,
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.create_product(payload)


@router.patch("/{product_id}", response_model=ProductOut, summary="Update a product")
def update_product(
    product_id: UUID,
    payload: ProductUpdate,
    service: ProductService = Depends(get_product_service),
) -> dict:
    return service.update_product(str(product_id), payload)


@router.delete("/{product_id}", response_model=MessageResponse, summary="Delete a product")
def delete_product(
    product_id: UUID,
    service: ProductService = Depends(get_product_service),
) -> MessageResponse:
    service.delete_product(str(product_id))
    return MessageResponse(message="Product deleted successfully.", id=str(product_id))
