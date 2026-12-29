from typing import Any, Dict, List, Optional, Tuple

from postgrest.exceptions import APIError
from supabase import Client

from app.core.exceptions import ConflictError


def _handle_api_error(exc: APIError, context: str) -> None:
    code = getattr(exc, "code", None)
    message = getattr(exc, "message", str(exc))
    if code == "23505":
        raise ConflictError(f"Duplicate value while {context}: {message}") from exc
    if code == "23503":
        raise ConflictError(f"Referenced record conflict while {context}: {message}") from exc
    raise exc


def _attach_category(row: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize PostgREST embedded `categories` relation into `category`."""
    item = dict(row)
    embedded = item.pop("categories", None)
    if isinstance(embedded, dict):
        item["category"] = embedded
    elif isinstance(embedded, list) and embedded:
        item["category"] = embedded[0]
    else:
        item["category"] = None
    return item


class SupabaseCatalogRepository:
    """Supabase PostgREST repository for categories and products."""

    _CATEGORY_COLUMNS = "id, name, slug, description, is_active, created_at, updated_at"
    _PRODUCT_SUMMARY_COLUMNS = "id, name, slug, brand, category_id, image_url"
    _PRODUCT_DETAIL_COLUMNS = (
        "id, name, slug, brand, category_id, image_url, description, is_active, "
        "created_at, updated_at, categories(id, name, slug, is_active)"
    )

    def __init__(self, client: Client):
        self.client = client

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------
    def list_categories(
        self,
        *,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[Dict[str, Any]], int]:
        start = (page - 1) * limit
        end = start + limit - 1
        query = (
            self.client.table("categories")
            .select(self._CATEGORY_COLUMNS, count="exact")
            .order("name", desc=False)
            .order("id", desc=False)
        )
        if not include_inactive:
            query = query.eq("is_active", True)
        resp = query.range(start, end).execute()
        return list(resp.data or []), int(resp.count or 0)

    def get_category_by_id(self, category_id: str) -> Optional[Dict[str, Any]]:
        resp = (
            self.client.table("categories")
            .select(self._CATEGORY_COLUMNS)
            .eq("id", category_id)
            .limit(1)
            .execute()
        )
        rows = resp.data or []
        return rows[0] if rows else None

    def get_category_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        resp = (
            self.client.table("categories")
            .select(self._CATEGORY_COLUMNS)
            .eq("slug", slug)
            .limit(1)
            .execute()
        )
        rows = resp.data or []
        return rows[0] if rows else None

    def create_category(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            resp = (
                self.client.table("categories")
                .insert({**payload, "is_active": True})
                .execute()
            )
            return resp.data[0]
        except APIError as exc:
            _handle_api_error(exc, "creating category")
            raise

    def update_category(self, category_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = (
                self.client.table("categories")
                .update(payload)
                .eq("id", category_id)
                .execute()
            )
            rows = resp.data or []
            return rows[0] if rows else None
        except APIError as exc:
            _handle_api_error(exc, "updating category")
            raise

    def has_active_products(self, category_id: str) -> bool:
        resp = (
            self.client.table("products")
            .select("id")
            .eq("category_id", category_id)
            .eq("is_active", True)
            .limit(1)
            .execute()
        )
        return bool(resp.data)

    # ------------------------------------------------------------------
    # Products
    # ------------------------------------------------------------------
    def list_products(
        self,
        *,
        include_inactive: bool = False,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[Dict[str, Any]], int]:
        start = (page - 1) * limit
        end = start + limit - 1
        if include_inactive:
            query = self.client.table("products").select(
                self._PRODUCT_SUMMARY_COLUMNS,
                count="exact",
            )
        else:
            query = (
                self.client.table("products")
                .select(
                    f"{self._PRODUCT_SUMMARY_COLUMNS}, categories!inner(id)",
                    count="exact",
                )
                .eq("is_active", True)
                .eq("categories.is_active", True)
            )
        resp = (
            query.order("name", desc=False)
            .order("id", desc=False)
            .range(start, end)
            .execute()
        )
        items = [
            {
                "id": row["id"],
                "name": row["name"],
                "slug": row["slug"],
                "brand": row["brand"],
                "category_id": row["category_id"],
                "image_url": row.get("image_url"),
            }
            for row in (resp.data or [])
        ]
        return items, int(resp.count or 0)

    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        resp = (
            self.client.table("products")
            .select(self._PRODUCT_DETAIL_COLUMNS)
            .eq("id", product_id)
            .limit(1)
            .execute()
        )
        rows = resp.data or []
        return _attach_category(rows[0]) if rows else None

    def get_product_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        resp = (
            self.client.table("products")
            .select(self._PRODUCT_DETAIL_COLUMNS)
            .eq("slug", slug)
            .limit(1)
            .execute()
        )
        rows = resp.data or []
        return _attach_category(rows[0]) if rows else None

    def create_product(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            resp = (
                self.client.table("products")
                .insert({**payload, "is_active": True})
                .execute()
            )
            created_id = resp.data[0]["id"]
            detail = self.get_product_by_id(created_id)
            return detail if detail is not None else resp.data[0]
        except APIError as exc:
            _handle_api_error(exc, "creating product")
            raise

    def update_product(self, product_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = (
                self.client.table("products")
                .update(payload)
                .eq("id", product_id)
                .execute()
            )
            rows = resp.data or []
            if not rows:
                return None
            return self.get_product_by_id(product_id)
        except APIError as exc:
            _handle_api_error(exc, "updating product")
            raise
