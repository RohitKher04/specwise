from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_category_service
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import MessageResponse
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=List[CategoryOut], summary="List all categories")
def list_categories(
    include_inactive: bool = Query(default=False, description="Include inactive categories."),
    include_counts: bool = Query(default=False, description="Include active product counts per category."),
    service: CategoryService = Depends(get_category_service),
) -> List[dict]:
    return service.list_categories(
        include_inactive=include_inactive,
        include_counts=include_counts,
    )


@router.get("/{category_id_or_slug}", response_model=CategoryOut, summary="Get category by ID or slug")
def get_category(
    category_id_or_slug: str,
    service: CategoryService = Depends(get_category_service),
) -> dict:
    return service.get_category(category_id_or_slug)


@router.post(
    "",
    response_model=CategoryOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category",
)
def create_category(
    payload: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
) -> dict:
    return service.create_category(payload)


@router.patch("/{category_id}", response_model=CategoryOut, summary="Update a category")
def update_category(
    category_id: UUID,
    payload: CategoryUpdate,
    service: CategoryService = Depends(get_category_service),
) -> dict:
    return service.update_category(str(category_id), payload)


@router.delete("/{category_id}", response_model=MessageResponse, summary="Delete a category")
def delete_category(
    category_id: UUID,
    service: CategoryService = Depends(get_category_service),
) -> MessageResponse:
    service.delete_category(str(category_id))
    return MessageResponse(message="Category deleted successfully.", id=str(category_id))
