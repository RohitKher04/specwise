from typing import Any, Dict, List

from app.core.exceptions import ConflictError, NotFoundError
from app.core.utils import ensure_unique_slug, is_valid_uuid, slugify
from app.repositories.interfaces import CatalogRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    def list_categories(
        self,
        *,
        include_inactive: bool = False,
        include_counts: bool = False,
    ) -> List[Dict[str, Any]]:
        categories = self.repo.list_categories(include_inactive=include_inactive)
        if include_counts:
            counts = self.repo.count_products_by_category()
            for cat in categories:
                cat["product_count"] = counts.get(cat["id"], 0)
        return categories

    def get_category(self, category_id_or_slug: str) -> Dict[str, Any]:
        if is_valid_uuid(category_id_or_slug):
            cat = self.repo.get_category_by_id(category_id_or_slug)
        else:
            cat = self.repo.get_category_by_slug(category_id_or_slug.lower())
        if not cat:
            raise NotFoundError(f"Category '{category_id_or_slug}' not found.")
        return cat

    def create_category(self, data: CategoryCreate) -> Dict[str, Any]:
        payload = data.model_dump()
        base_slug = slugify(payload["slug"] or payload["name"])
        if payload.get("slug"):
            if self.repo.get_category_by_slug(base_slug):
                raise ConflictError(f"Category slug '{base_slug}' already exists.")
            payload["slug"] = base_slug
        else:
            existing = {c["slug"] for c in self.repo.list_categories(include_inactive=True)}
            payload["slug"] = ensure_unique_slug(base_slug, existing)
        return self.repo.create_category(payload)

    def update_category(self, category_id: str, data: CategoryUpdate) -> Dict[str, Any]:
        existing = self.repo.get_category_by_id(category_id)
        if not existing:
            raise NotFoundError(f"Category '{category_id}' not found.")
        payload = data.model_dump(exclude_unset=True)
        if "slug" in payload and payload["slug"] is not None:
            normalized = slugify(payload["slug"])
            conflict = self.repo.get_category_by_slug(normalized)
            if conflict and conflict["id"] != category_id:
                raise ConflictError(f"Category slug '{normalized}' already exists.")
            payload["slug"] = normalized
        if not payload:
            return existing
        updated = self.repo.update_category(category_id, payload)
        if not updated:
            raise NotFoundError(f"Category '{category_id}' not found.")
        return updated

    def delete_category(self, category_id: str) -> None:
        if not self.repo.get_category_by_id(category_id):
            raise NotFoundError(f"Category '{category_id}' not found.")
        deleted = self.repo.delete_category(category_id)
        if not deleted:
            raise NotFoundError(f"Category '{category_id}' not found.")
