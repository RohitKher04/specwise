from typing import List, Union
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_specification_service
from app.schemas.common import MessageResponse
from app.schemas.specification import (
    SpecificationBulkRequest,
    SpecificationCreate,
    SpecificationGroupOut,
    SpecificationOut,
    SpecificationUpdate,
)
from app.services.specification_service import SpecificationService

router = APIRouter(
    prefix="/products/{product_id}/specifications",
    tags=["Product Specifications"],
)


@router.get(
    "",
    response_model=Union[List[SpecificationGroupOut], List[SpecificationOut]],
    summary="List specifications for a product",
)
def list_specifications(
    product_id: UUID,
    grouped: bool = Query(default=False, description="Return specifications grouped by spec_group."),
    service: SpecificationService = Depends(get_specification_service),
) -> List[dict]:
    return service.list_specifications(str(product_id), grouped=grouped)


@router.post(
    "",
    response_model=SpecificationOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add a specification to a product",
)
def create_specification(
    product_id: UUID,
    payload: SpecificationCreate,
    service: SpecificationService = Depends(get_specification_service),
) -> dict:
    return service.create_specification(str(product_id), payload)


@router.post(
    "/bulk",
    response_model=List[SpecificationOut],
    status_code=status.HTTP_200_OK,
    summary="Bulk add or update specifications for a product",
)
def bulk_upsert_specifications(
    product_id: UUID,
    payload: SpecificationBulkRequest,
    service: SpecificationService = Depends(get_specification_service),
) -> List[dict]:
    return service.bulk_upsert_specifications(str(product_id), payload)


@router.patch(
    "/{spec_id}",
    response_model=SpecificationOut,
    summary="Update a specification",
)
def update_specification(
    product_id: UUID,
    spec_id: UUID,
    payload: SpecificationUpdate,
    service: SpecificationService = Depends(get_specification_service),
) -> dict:
    return service.update_specification(str(product_id), str(spec_id), payload)


@router.delete(
    "/{spec_id}",
    response_model=MessageResponse,
    summary="Delete a specification",
)
def delete_specification(
    product_id: UUID,
    spec_id: UUID,
    service: SpecificationService = Depends(get_specification_service),
) -> MessageResponse:
    service.delete_specification(str(product_id), str(spec_id))
    return MessageResponse(message="Specification deleted successfully.", id=str(spec_id))
