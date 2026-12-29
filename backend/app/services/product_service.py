import math
from typing import Any, Dict

from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.interfaces import CatalogRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    def list_products(
        self,
        *,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Dict[str, Any]:
        items, total = self.repo.list_products(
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

    def get_product_detail(self, product_id: str, *, is_admin: bool = False) -> Dict[str, Any]:
        product = self.repo.get_product_by_id(product_id)
        if not product:
            raise NotFoundError(f"Product '{product_id}' not found.")

        category = product.get("category") or {}
        if not is_admin and (not product["is_active"] or not category.get("is_active", False)):
            raise NotFoundError(f"Product '{product_id}' not found.")
        return product

    def create_product(self, data: ProductCreate) -> Dict[str, Any]:
        payload = data.model_dump()
        category_id = str(payload["category_id"])
        category = self.repo.get_category_by_id(category_id)
        if not category:
            raise NotFoundError(f"Category '{category_id}' not found.")
        if not category["is_active"]:
            raise ConflictError(f"Category '{category_id}' is inactive.")
        payload["category_id"] = category_id

        if self.repo.get_product_by_slug(payload["slug"]):
            raise ConflictError(f"Product slug '{payload['slug']}' already exists.")

        return self.repo.create_product(payload)

    def update_product(self, product_id: str, data: ProductUpdate) -> Dict[str, Any]:
        existing = self.repo.get_product_by_id(product_id)
        if not existing:
            raise NotFoundError(f"Product '{product_id}' not found.")

        payload = data.model_dump(exclude_unset=True)
        if not payload:
            return existing

        target_category_id = str(existing["category_id"])
        if "category_id" in payload:
            if payload["category_id"] is None:
                raise ConflictError("Product category_id cannot be null.")
            target_category_id = str(payload["category_id"])
            category = self.repo.get_category_by_id(target_category_id)
            if not category:
                raise NotFoundError(f"Category '{target_category_id}' not found.")
            if not category["is_active"]:
                raise ConflictError(f"Category '{target_category_id}' is inactive.")
            payload["category_id"] = target_category_id

        # Prevent reactivating a product under an inactive category.
        if payload.get("is_active") is True and "category_id" not in payload:
            current_category = self.repo.get_category_by_id(target_category_id)
            if not current_category or not current_category["is_active"]:
                raise ConflictError(f"Category '{target_category_id}' is inactive.")

        if "slug" in payload:
            if payload["slug"] is None:
                raise ConflictError("Product slug cannot be null.")
            conflict = self.repo.get_product_by_slug(payload["slug"])
            if conflict and conflict["id"] != product_id:
                raise ConflictError(f"Product slug '{payload['slug']}' already exists.")

        updated = self.repo.update_product(product_id, payload)
        if not updated:
            raise NotFoundError(f"Product '{product_id}' not found.")
        return updated
