from collections import defaultdict
from typing import Any, Dict, List

from app.core.exceptions import NotFoundError
from app.repositories.interfaces import CatalogRepository
from app.schemas.specification import (
    SpecificationBulkRequest,
    SpecificationCreate,
    SpecificationUpdate,
)


def group_specifications(specs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Group a flat list of specification dicts by `spec_group`, preserving order."""
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    group_order: List[str] = []
    for spec in specs:
        group = spec.get("spec_group") or "General"
        if group not in grouped:
            group_order.append(group)
        grouped[group].append(spec)
    return [{"spec_group": name, "items": grouped[name]} for name in group_order]


class SpecificationService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    def _ensure_product_exists(self, product_id: str) -> None:
        if not self.repo.get_product_by_id(product_id):
            raise NotFoundError(f"Product '{product_id}' not found.")

    def list_specifications(self, product_id: str, *, grouped: bool = False) -> List[Dict[str, Any]]:
        self._ensure_product_exists(product_id)
        specs = self.repo.list_specifications(product_id)
        if grouped:
            return group_specifications(specs)
        return specs

    def create_specification(self, product_id: str, data: SpecificationCreate) -> Dict[str, Any]:
        self._ensure_product_exists(product_id)
        return self.repo.create_specification(product_id, data.model_dump())

    def bulk_upsert_specifications(
        self,
        product_id: str,
        data: SpecificationBulkRequest,
    ) -> List[Dict[str, Any]]:
        self._ensure_product_exists(product_id)
        # Deduplicate within the same batch by (spec_group, spec_key), keeping last entry.
        deduped: Dict[tuple[str, str], Dict[str, Any]] = {}
        for item in data.specifications:
            dumped = item.model_dump()
            deduped[(dumped["spec_group"], dumped["spec_key"])] = dumped
        return self.repo.bulk_upsert_specifications(product_id, list(deduped.values()))

    def update_specification(
        self,
        product_id: str,
        spec_id: str,
        data: SpecificationUpdate,
    ) -> Dict[str, Any]:
        self._ensure_product_exists(product_id)
        existing = self.repo.get_specification_by_id(spec_id, product_id=product_id)
        if not existing:
            raise NotFoundError(
                f"Specification '{spec_id}' not found for product '{product_id}'."
            )
        payload = data.model_dump(exclude_unset=True)
        if not payload:
            return existing
        updated = self.repo.update_specification(product_id, spec_id, payload)
        if not updated:
            raise NotFoundError(
                f"Specification '{spec_id}' not found for product '{product_id}'."
            )
        return updated

    def delete_specification(self, product_id: str, spec_id: str) -> None:
        self._ensure_product_exists(product_id)
        if not self.repo.delete_specification(product_id, spec_id):
            raise NotFoundError(
                f"Specification '{spec_id}' not found for product '{product_id}'."
            )
