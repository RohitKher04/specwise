import math
from typing import Any, Dict, List, Optional

from app.core.exceptions import ConflictError, NotFoundError
from app.core.utils import ensure_unique_slug, is_valid_uuid, slugify
from app.repositories.interfaces import CatalogRepository
from app.schemas.product import ProductCreate, ProductSortBy, ProductUpdate
from app.services.specification_service import group_specifications


def _parse_brands(brand: Optional[str]) -> Optional[List[str]]:
    if not brand:
        return None
    items = [item.strip() for item in brand.split(",") if item.strip()]
    return items or None


class ProductService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    def _resolve_category_id(self, category: Optional[str]) -> Optional[str]:
        if not category:
            return None
        if is_valid_uuid(category):
            found = self.repo.get_category_by_id(category)
        else:
            found = self.repo.get_category_by_slug(category.lower())
        return found["id"] if found else None

    def list_products(
        self,
        *,
        q: Optional[str] = None,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        spec_key: Optional[str] = None,
        spec_value: Optional[str] = None,
        is_featured: Optional[bool] = None,
        include_inactive: bool = False,
        sort_by: ProductSortBy = ProductSortBy.NEWEST,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        category_id = self._resolve_category_id(category)
        if category and category_id is None:
            return {
                "items": [],
                "total": 0,
                "page": page,
                "page_size": page_size,
                "total_pages": 0,
            }

        items, total = self.repo.list_products(
            q=q,
            category_id=category_id,
            brands=_parse_brands(brand),
            spec_key=spec_key,
            spec_value=spec_value,
            is_featured=is_featured,
            include_inactive=include_inactive,
            sort_by=sort_by,
            page=page,
            page_size=page_size,
        )
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    def list_featured_products(self, *, limit: int = 8) -> List[Dict[str, Any]]:
        items, _ = self.repo.list_products(
            is_featured=True,
            include_inactive=False,
            sort_by=ProductSortBy.NEWEST,
            page=1,
            page_size=limit,
        )
        return items

    def get_product_detail(self, product_id_or_slug: str) -> Dict[str, Any]:
        if is_valid_uuid(product_id_or_slug):
            product = self.repo.get_product_by_id(product_id_or_slug)
        else:
            product = self.repo.get_product_by_slug(product_id_or_slug.lower())
        if not product:
            raise NotFoundError(f"Product '{product_id_or_slug}' not found.")

        specs = self.repo.list_specifications(product["id"])
        return {
            **product,
            "specifications": specs,
            "grouped_specifications": group_specifications(specs),
        }

    def create_product(self, data: ProductCreate) -> Dict[str, Any]:
        payload = data.model_dump()
        category_id = str(payload["category_id"])
        if not self.repo.get_category_by_id(category_id):
            raise NotFoundError(f"Category '{category_id}' not found.")
        payload["category_id"] = category_id

        base_slug = slugify(payload["slug"] or payload["name"])
        if payload.get("slug"):
            if self.repo.get_product_by_slug(base_slug):
                raise ConflictError(f"Product slug '{base_slug}' already exists.")
            payload["slug"] = base_slug
        else:
            existing_rows, _ = self.repo.list_products(
                include_inactive=True,
                page=1,
                page_size=1000,
            )
            existing_slugs = {row["slug"] for row in existing_rows}
            payload["slug"] = ensure_unique_slug(base_slug, existing_slugs)

        return self.repo.create_product(payload)

    def update_product(self, product_id: str, data: ProductUpdate) -> Dict[str, Any]:
        existing = self.repo.get_product_by_id(product_id)
        if not existing:
            raise NotFoundError(f"Product '{product_id}' not found.")

        payload = data.model_dump(exclude_unset=True)
        if "category_id" in payload and payload["category_id"] is not None:
            cat_id = str(payload["category_id"])
            if not self.repo.get_category_by_id(cat_id):
                raise NotFoundError(f"Category '{cat_id}' not found.")
            payload["category_id"] = cat_id

        if "slug" in payload and payload["slug"] is not None:
            normalized = slugify(payload["slug"])
            conflict = self.repo.get_product_by_slug(normalized)
            if conflict and conflict["id"] != product_id:
                raise ConflictError(f"Product slug '{normalized}' already exists.")
            payload["slug"] = normalized

        if not payload:
            return existing
        updated = self.repo.update_product(product_id, payload)
        if not updated:
            raise NotFoundError(f"Product '{product_id}' not found.")
        return updated

    def delete_product(self, product_id: str) -> None:
        if not self.repo.get_product_by_id(product_id):
            raise NotFoundError(f"Product '{product_id}' not found.")
        deleted = self.repo.delete_product(product_id)
        if not deleted:
            raise NotFoundError(f"Product '{product_id}' not found.")

    def list_brands(
        self,
        *,
        category: Optional[str] = None,
        include_inactive: bool = False,
    ) -> List[str]:
        category_id = self._resolve_category_id(category)
        if category and category_id is None:
            return []
        return self.repo.list_brands(category_id=category_id, include_inactive=include_inactive)

    def get_filter_options(
        self,
        *,
        category: Optional[str] = None,
        include_inactive: bool = False,
    ) -> Dict[str, Any]:
        category_id = self._resolve_category_id(category)
        if category and category_id is None:
            return {"brands": [], "spec_facets": {}}
        return {
            "brands": self.repo.list_brands(category_id=category_id, include_inactive=include_inactive),
            "spec_facets": self.repo.list_spec_facets(
                category_id=category_id,
                include_inactive=include_inactive,
            ),
        }
