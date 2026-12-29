from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_category_service
from app.core.auth import AuthenticatedUser, get_optional_user, require_admin
from app.core.exceptions import ForbiddenError
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import PaginatedResponse
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=PaginatedResponse[CategoryOut], summary="List categories")
def list_categories(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    include_inactive: bool = Query(default=False, description="Include inactive categories (admin only)."),
    user: Optional[AuthenticatedUser] = Depends(get_optional_user),
    service: CategoryService = Depends(get_category_service),
) -> dict:
    if include_inactive and (user is None or not user.is_admin):
        raise ForbiddenError("Admin access required to include inactive categories.")
    return service.list_categories(
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


@router.post(
    "",
    response_model=CategoryOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create category",
)
def create_category(
    payload: CategoryCreate,
    _admin: AuthenticatedUser = Depends(require_admin),
    service: CategoryService = Depends(get_category_service),
) -> dict:
    return service.create_category(payload)


@router.patch("/{id}", response_model=CategoryOut, summary="Edit or archive category")
def update_category(
    id: UUID,
    payload: CategoryUpdate,
    _admin: AuthenticatedUser = Depends(require_admin),
    service: CategoryService = Depends(get_category_service),
) -> dict:
    return service.update_category(str(id), payload)
