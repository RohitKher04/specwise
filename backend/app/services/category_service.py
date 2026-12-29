import math
from typing import Any, Dict

from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.interfaces import CatalogRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    def list_categories(
        self,
        *,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Dict[str, Any]:
        items, total = self.repo.list_categories(
            include_inactive=include_inactive,
            page=page,
            limit=limit,
        )
        total_pages = math.ceil(total / limit) if total > 0 else 0
        return {
            "items": items,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages,
        }

    def create_category(self, data: CategoryCreate) -> Dict[str, Any]:
        payload = data.model_dump()
        if self.repo.get_category_by_slug(payload["slug"]):
            raise ConflictError(f"Category slug '{payload['slug']}' already exists.")
        return self.repo.create_category(payload)

    def update_category(self, category_id: str, data: CategoryUpdate) -> Dict[str, Any]:
        existing = self.repo.get_category_by_id(category_id)
        if not existing:
            raise NotFoundError(f"Category '{category_id}' not found.")

        payload = data.model_dump(exclude_unset=True)
        if not payload:
            return existing

        if "slug" in payload:
            if payload["slug"] is None:
                raise ConflictError("Category slug cannot be null.")
            conflict = self.repo.get_category_by_slug(payload["slug"])
            if conflict and conflict["id"] != category_id:
                raise ConflictError(f"Category slug '{payload['slug']}' already exists.")

        if payload.get("is_active") is False and self.repo.has_active_products(category_id):
            raise ConflictError(
                "Cannot archive category while active products exist in it."
            )

        updated = self.repo.update_category(category_id, payload)
        if not updated:
            raise NotFoundError(f"Category '{category_id}' not found.")
        return updated
