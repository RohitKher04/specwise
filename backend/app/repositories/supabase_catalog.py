from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

from postgrest.exceptions import APIError
from supabase import Client

from app.core.exceptions import ConflictError
from app.schemas.product import ProductSortBy


_SORT_MAP: Dict[ProductSortBy, Tuple[str, bool]] = {
    ProductSortBy.NEWEST: ("created_at", True),
    ProductSortBy.OLDEST: ("created_at", False),
    ProductSortBy.NAME_ASC: ("name", False),
    ProductSortBy.NAME_DESC: ("name", True),
    ProductSortBy.BRAND_ASC: ("brand", False),
    ProductSortBy.BRAND_DESC: ("brand", True),
}


def _sanitize_search_term(term: str) -> str:
    """Escape characters that have special meaning inside PostgREST `or` filters."""
    return term.replace(",", " ").replace("(", " ").replace(")", " ").replace("%", "").strip()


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


def _handle_api_error(exc: APIError, context: str) -> None:
    code = getattr(exc, "code", None)
    message = getattr(exc, "message", str(exc))
    if code == "23505":
        raise ConflictError(f"Duplicate value while {context}: {message}") from exc
    if code == "23503":
        raise ConflictError(f"Referenced record conflict while {context}: {message}") from exc
    raise exc


class SupabaseCatalogRepository:
    """Supabase PostgREST repository for Product Discovery & Catalog."""

    def __init__(self, client: Client):
        self.client = client

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------
    def list_categories(self, *, include_inactive: bool = False) -> List[Dict[str, Any]]:
        query = (
            self.client.table("categories")
            .select("*")
            .order("display_order", desc=False)
            .order("name", desc=False)
        )
        if not include_inactive:
            query = query.eq("is_active", True)
        return list(query.execute().data or [])

    def get_category_by_id(self, category_id: str) -> Optional[Dict[str, Any]]:
        resp = self.client.table("categories").select("*").eq("id", category_id).limit(1).execute()
        rows = resp.data or []
        return rows[0] if rows else None

    def get_category_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        resp = self.client.table("categories").select("*").eq("slug", slug).limit(1).execute()
        rows = resp.data or []
        return rows[0] if rows else None

    def create_category(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            resp = self.client.table("categories").insert(payload).execute()
            return resp.data[0]
        except APIError as exc:
            _handle_api_error(exc, "creating category")
            raise

    def update_category(self, category_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = self.client.table("categories").update(payload).eq("id", category_id).execute()
            rows = resp.data or []
            return rows[0] if rows else None
        except APIError as exc:
            _handle_api_error(exc, "updating category")
            raise

    def delete_category(self, category_id: str) -> bool:
        try:
            resp = self.client.table("categories").delete().eq("id", category_id).execute()
            return bool(resp.data)
        except APIError as exc:
            _handle_api_error(exc, "deleting category")
            raise

    def count_products_by_category(self) -> Dict[str, int]:
        resp = self.client.table("products").select("category_id").eq("is_active", True).execute()
        counts: Dict[str, int] = defaultdict(int)
        for row in resp.data or []:
            counts[row["category_id"]] += 1
        return dict(counts)

    # ------------------------------------------------------------------
    # Products
    # ------------------------------------------------------------------
    def _find_product_ids_matching_spec(
        self,
        spec_key: Optional[str],
        spec_value: Optional[str],
    ) -> Optional[List[str]]:
        if not spec_key and not spec_value:
            return None
        spec_query = self.client.table("product_specifications").select("product_id")
        if spec_key:
            spec_query = spec_query.ilike("spec_key", spec_key.strip())
        if spec_value:
            spec_query = spec_query.ilike("spec_value", f"%{spec_value.strip()}%")
        rows = spec_query.execute().data or []
        return sorted({row["product_id"] for row in rows})

    def list_products(
        self,
        *,
        q: Optional[str] = None,
        category_id: Optional[str] = None,
        brands: Optional[List[str]] = None,
        spec_key: Optional[str] = None,
        spec_value: Optional[str] = None,
        is_featured: Optional[bool] = None,
        include_inactive: bool = False,
        sort_by: ProductSortBy = ProductSortBy.NEWEST,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Dict[str, Any]], int]:
        matched_ids = self._find_product_ids_matching_spec(spec_key, spec_value)
        if matched_ids is not None and len(matched_ids) == 0:
            return [], 0

        query = self.client.table("products").select(
            "*, categories(id, name, slug)",
            count="exact",
        )

        if not include_inactive:
            query = query.eq("is_active", True)
        if category_id:
            query = query.eq("category_id", category_id)
        if is_featured is not None:
            query = query.eq("is_featured", is_featured)
        if brands:
            if len(brands) == 1:
                query = query.ilike("brand", brands[0])
            else:
                brand_filter = ",".join(f"brand.ilike.{b}" for b in brands)
                query = query.or_(brand_filter)
        if matched_ids is not None:
            query = query.in_("id", matched_ids)
        if q:
            safe_q = _sanitize_search_term(q)
            if safe_q:
                pattern = f"%{safe_q}%"
                query = query.or_(
                    f"name.ilike.{pattern},brand.ilike.{pattern},"
                    f"model_number.ilike.{pattern},description.ilike.{pattern}"
                )

        sort_col, is_desc = _SORT_MAP.get(sort_by, ("created_at", True))
        query = query.order(sort_col, desc=is_desc)
        if sort_col != "name":
            query = query.order("name", desc=False)

        start = (page - 1) * page_size
        end = start + page_size - 1
        resp = query.range(start, end).execute()

        rows = [_attach_category(r) for r in (resp.data or [])]
        total = resp.count if resp.count is not None else len(rows)
        return rows, total

    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        resp = (
            self.client.table("products")
            .select("*, categories(id, name, slug)")
            .eq("id", product_id)
            .limit(1)
            .execute()
        )
        rows = resp.data or []
        return _attach_category(rows[0]) if rows else None

    def get_product_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        resp = (
            self.client.table("products")
            .select("*, categories(id, name, slug)")
            .eq("slug", slug)
            .limit(1)
            .execute()
        )
        rows = resp.data or []
        return _attach_category(rows[0]) if rows else None

    def create_product(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            resp = self.client.table("products").insert(payload).execute()
            created = resp.data[0]
            return self.get_product_by_id(created["id"]) or created
        except APIError as exc:
            _handle_api_error(exc, "creating product")
            raise

    def update_product(self, product_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = self.client.table("products").update(payload).eq("id", product_id).execute()
            if not resp.data:
                return None
            return self.get_product_by_id(product_id) or resp.data[0]
        except APIError as exc:
            _handle_api_error(exc, "updating product")
            raise

    def delete_product(self, product_id: str) -> bool:
        try:
            resp = self.client.table("products").delete().eq("id", product_id).execute()
            return bool(resp.data)
        except APIError as exc:
            _handle_api_error(exc, "deleting product")
            raise

    def list_brands(self, *, category_id: Optional[str] = None, include_inactive: bool = False) -> List[str]:
        query = self.client.table("products").select("brand")
        if not include_inactive:
            query = query.eq("is_active", True)
        if category_id:
            query = query.eq("category_id", category_id)
        rows = query.execute().data or []
        unique = {row["brand"].strip() for row in rows if row.get("brand")}
        return sorted(unique, key=str.lower)

    def list_spec_facets(
        self,
        *,
        category_id: Optional[str] = None,
        include_inactive: bool = False,
    ) -> Dict[str, List[str]]:
        prod_query = self.client.table("products").select("id")
        if not include_inactive:
            prod_query = prod_query.eq("is_active", True)
        if category_id:
            prod_query = prod_query.eq("category_id", category_id)
        product_ids = [row["id"] for row in (prod_query.execute().data or [])]
        if not product_ids:
            return {}

        spec_rows = (
            self.client.table("product_specifications")
            .select("spec_key, spec_value")
            .in_("product_id", product_ids)
            .execute()
            .data
            or []
        )
        facets: Dict[str, set[str]] = defaultdict(set)
        for row in spec_rows:
            if row.get("spec_key") and row.get("spec_value"):
                facets[row["spec_key"]].add(row["spec_value"])
        return {key: sorted(values, key=str.lower) for key, values in sorted(facets.items())}

    # ------------------------------------------------------------------
    # Specifications
    # ------------------------------------------------------------------
    def list_specifications(self, product_id: str) -> List[Dict[str, Any]]:
        resp = (
            self.client.table("product_specifications")
            .select("*")
            .eq("product_id", product_id)
            .order("spec_group", desc=False)
            .order("display_order", desc=False)
            .order("spec_key", desc=False)
            .execute()
        )
        return list(resp.data or [])

    def get_specification_by_id(
        self,
        spec_id: str,
        *,
        product_id: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        query = self.client.table("product_specifications").select("*").eq("id", spec_id)
        if product_id:
            query = query.eq("product_id", product_id)
        rows = query.limit(1).execute().data or []
        return rows[0] if rows else None

    def create_specification(self, product_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        row = {**payload, "product_id": product_id}
        try:
            resp = self.client.table("product_specifications").insert(row).execute()
            return resp.data[0]
        except APIError as exc:
            _handle_api_error(exc, "creating specification")
            raise

    def bulk_upsert_specifications(
        self,
        product_id: str,
        payloads: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        rows = [{**item, "product_id": product_id} for item in payloads]
        try:
            resp = (
                self.client.table("product_specifications")
                .upsert(rows, on_conflict="product_id,spec_group,spec_key")
                .execute()
            )
            return list(resp.data or [])
        except APIError as exc:
            _handle_api_error(exc, "upserting specifications")
            raise

    def update_specification(
        self,
        product_id: str,
        spec_id: str,
        payload: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        try:
            resp = (
                self.client.table("product_specifications")
                .update(payload)
                .eq("id", spec_id)
                .eq("product_id", product_id)
                .execute()
            )
            rows = resp.data or []
            return rows[0] if rows else None
        except APIError as exc:
            _handle_api_error(exc, "updating specification")
            raise

    def delete_specification(self, product_id: str, spec_id: str) -> bool:
        resp = (
            self.client.table("product_specifications")
            .delete()
            .eq("id", spec_id)
            .eq("product_id", product_id)
            .execute()
        )
        return bool(resp.data)
