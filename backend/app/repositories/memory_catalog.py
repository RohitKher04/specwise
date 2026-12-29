from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from app.core.exceptions import ConflictError
from app.schemas.product import ProductSortBy


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class InMemoryCatalogRepository:
    """In-memory catalog repository for unit tests and local mock mode (USE_MOCK_DB=true)."""

    def __init__(self, *, seed: bool = True):
        self.categories: Dict[str, Dict[str, Any]] = {}
        self.products: Dict[str, Dict[str, Any]] = {}
        self.specifications: Dict[str, Dict[str, Any]] = {}
        if seed:
            self._seed_defaults()

    def _seed_defaults(self) -> None:
        now = _now_iso()
        cats = [
            ("11111111-1111-1111-1111-111111111101", "Smartphones", "smartphones", "Flagship and value smartphones.", 1),
            ("11111111-1111-1111-1111-111111111102", "Laptops", "laptops", "Ultrabooks and creator laptops.", 2),
               
        ]
        for cid, name, slug, desc, order in cats:
            self.categories[cid] = {
                "id": cid,
                "name": name,
                "slug": slug,
                "description": desc,
                "image_url": None,
                "display_order": order,
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            }

        prods = [
            (
                "22222222-2222-2222-2222-222222222201",
                "11111111-1111-1111-1111-111111111101",
                "Apple iPhone 16 Pro",
                "apple-iphone-16-pro",
                "Apple",
                "A3293",
                "Titanium smartphone with A18 Pro chip and 6.3-inch OLED display.",
                True,
                "2026-12-01T10:00:00+00:00",
            ),
            (
                "22222222-2222-2222-2222-222222222202",
                "11111111-1111-1111-1111-111111111101",
                "Samsung Galaxy S24 Ultra",
                "samsung-galaxy-s24-ultra",
                "Samsung",
                "SM-S928B",
                "Flagship Android phone with built-in S Pen and 200MP camera.",
                True,
                "2026-12-02T10:00:00+00:00",
            ),
            (
                "22222222-2222-2222-2222-222222222204",
                "11111111-1111-1111-1111-111111111102",
                "Apple MacBook Air 13-inch M3",
                "apple-macbook-air-13-m3",
                "Apple",
                "MRXN3HN/A",
                "Fanless ultraportable laptop with Apple M3 chip.",
                True,
                "2026-12-03T10:00:00+00:00",
            ),
            (
                "22222222-2222-2222-2222-222222222206",
                "11111111-1111-1111-1111-111111111103",
                "Sony WH-1000XM5",
                "sony-wh-1000xm5",
                "Sony",
                "WH1000XM5/B",
                "Wireless noise-canceling headphones with 30-hour battery life.",
                False,
                "2026-12-04T10:00:00+00:00",
            ),
        ]
        for pid, cid, name, slug, brand, model, desc, featured, created in prods:
            self.products[pid] = {
                "id": pid,
                "category_id": cid,
                "name": name,
                "slug": slug,
                "brand": brand,
                "model_number": model,
                "description": desc,
                "image_url": None,
                "gallery_urls": [],
                "is_featured": featured,
                "is_active": True,
                "created_at": created,
                "updated_at": created,
            }

        specs = [
            ("22222222-2222-2222-2222-222222222201", "Display", "Screen Size", "6.3", "inches", 1),
            ("22222222-2222-2222-2222-222222222201", "Memory", "RAM", "8", "GB", 1),
            ("22222222-2222-2222-2222-222222222202", "Display", "Screen Size", "6.8", "inches", 1),
            ("22222222-2222-2222-2222-222222222202", "Memory", "RAM", "12", "GB", 1),
            ("22222222-2222-2222-2222-222222222204", "Memory", "RAM", "16", "GB", 1),
            ("22222222-2222-2222-2222-222222222206", "Battery", "Battery Life", "30", "hours", 1),
        ]
        for pid, group, key, value, unit, order in specs:
            sid = str(uuid4())
            self.specifications[sid] = {
                "id": sid,
                "product_id": pid,
                "spec_group": group,
                "spec_key": key,
                "spec_value": value,
                "unit": unit,
                "display_order": order,
                "created_at": now,
                "updated_at": now,
            }

    def _hydrate_product(self, row: Dict[str, Any]) -> Dict[str, Any]:
        cat = self.categories.get(row["category_id"])
        return {
            **row,
            "gallery_urls": list(row.get("gallery_urls", [])),
            "category": {"id": cat["id"], "name": cat["name"], "slug": cat["slug"]} if cat else None,
        }

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------
    def list_categories(self, *, include_inactive: bool = False) -> List[Dict[str, Any]]:
        items = [
            dict(c)
            for c in self.categories.values()
            if include_inactive or c["is_active"]
        ]
        items.sort(key=lambda c: (c["display_order"], c["name"].lower()))
        return items

    def get_category_by_id(self, category_id: str) -> Optional[Dict[str, Any]]:
        cat = self.categories.get(category_id)
        return dict(cat) if cat else None

    def get_category_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        for cat in self.categories.values():
            if cat["slug"] == slug:
                return dict(cat)
        return None

    def create_category(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if any(c["slug"] == payload["slug"] for c in self.categories.values()):
            raise ConflictError(f"Category slug '{payload['slug']}' already exists.")
        now = _now_iso()
        cid = str(uuid4())
        row = {
            "id": cid,
            "name": payload["name"],
            "slug": payload["slug"],
            "description": payload.get("description"),
            "image_url": payload.get("image_url"),
            "display_order": payload.get("display_order", 0),
            "is_active": payload.get("is_active", True),
            "created_at": now,
            "updated_at": now,
        }
        self.categories[cid] = row
        return dict(row)

    def update_category(self, category_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        cat = self.categories.get(category_id)
        if not cat:
            return None
        new_slug = payload.get("slug")
        if new_slug and any(c["slug"] == new_slug and cid != category_id for cid, c in self.categories.items()):
            raise ConflictError(f"Category slug '{new_slug}' already exists.")
        cat.update(payload)
        cat["updated_at"] = _now_iso()
        return dict(cat)

    def delete_category(self, category_id: str) -> bool:
        if category_id not in self.categories:
            return False
        if any(p["category_id"] == category_id for p in self.products.values()):
            raise ConflictError("Cannot delete category while products reference it.")
        del self.categories[category_id]
        return True

    def count_products_by_category(self) -> Dict[str, int]:
        counts: Dict[str, int] = defaultdict(int)
        for p in self.products.values():
            if p["is_active"]:
                counts[p["category_id"]] += 1
        return dict(counts)

    # ------------------------------------------------------------------
    # Products
    # ------------------------------------------------------------------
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
        matched_ids: Optional[set[str]] = None
        if spec_key or spec_value:
            matched_ids = set()
            key_l = spec_key.strip().lower() if spec_key else None
            val_l = spec_value.strip().lower() if spec_value else None
            for spec in self.specifications.values():
                if key_l and spec["spec_key"].lower() != key_l:
                    continue
                if val_l and val_l not in spec["spec_value"].lower():
                    continue
                matched_ids.add(spec["product_id"])

        q_l = q.strip().lower() if q else None
        brands_l = {b.lower() for b in brands} if brands else None

        filtered: List[Dict[str, Any]] = []
        for p in self.products.values():
            if not include_inactive and not p["is_active"]:
                continue
            if category_id and p["category_id"] != category_id:
                continue
            if is_featured is not None and p["is_featured"] != is_featured:
                continue
            if brands_l and p["brand"].lower() not in brands_l:
                continue
            if matched_ids is not None and p["id"] not in matched_ids:
                continue
            if q_l:
                haystack = " ".join(
                    [
                        p.get("name") or "",
                        p.get("brand") or "",
                        p.get("model_number") or "",
                        p.get("description") or "",
                    ]
                ).lower()
                if q_l not in haystack:
                    continue
            filtered.append(p)

        if sort_by == ProductSortBy.NEWEST:
            filtered.sort(key=lambda x: (x["created_at"], x["name"].lower()), reverse=True)
        elif sort_by == ProductSortBy.OLDEST:
            filtered.sort(key=lambda x: (x["created_at"], x["name"].lower()))
        elif sort_by == ProductSortBy.NAME_ASC:
            filtered.sort(key=lambda x: x["name"].lower())
        elif sort_by == ProductSortBy.NAME_DESC:
            filtered.sort(key=lambda x: x["name"].lower(), reverse=True)
        elif sort_by == ProductSortBy.BRAND_ASC:
            filtered.sort(key=lambda x: (x["brand"].lower(), x["name"].lower()))
        elif sort_by == ProductSortBy.BRAND_DESC:
            filtered.sort(key=lambda x: (x["brand"].lower(), x["name"].lower()), reverse=True)

        total = len(filtered)
        start = (page - 1) * page_size
        page_rows = [self._hydrate_product(p) for p in filtered[start : start + page_size]]
        return page_rows, total

    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        prod = self.products.get(product_id)
        return self._hydrate_product(prod) if prod else None

    def get_product_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        for prod in self.products.values():
            if prod["slug"] == slug:
                return self._hydrate_product(prod)
        return None

    def create_product(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if any(p["slug"] == payload["slug"] for p in self.products.values()):
            raise ConflictError(f"Product slug '{payload['slug']}' already exists.")
        now = _now_iso()
        pid = str(uuid4())
        row = {
            "id": pid,
            "category_id": payload["category_id"],
            "name": payload["name"],
            "slug": payload["slug"],
            "brand": payload["brand"],
            "model_number": payload.get("model_number"),
            "description": payload.get("description"),
            "image_url": payload.get("image_url"),
            "gallery_urls": list(payload.get("gallery_urls", [])),
            "is_featured": payload.get("is_featured", False),
            "is_active": payload.get("is_active", True),
            "created_at": now,
            "updated_at": now,
        }
        self.products[pid] = row
        return self._hydrate_product(row)

    def update_product(self, product_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        prod = self.products.get(product_id)
        if not prod:
            return None
        new_slug = payload.get("slug")
        if new_slug and any(p["slug"] == new_slug and pid != product_id for pid, p in self.products.items()):
            raise ConflictError(f"Product slug '{new_slug}' already exists.")
        prod.update(payload)
        prod["updated_at"] = _now_iso()
        return self._hydrate_product(prod)

    def delete_product(self, product_id: str) -> bool:
        if product_id not in self.products:
            return False
        del self.products[product_id]
        to_remove = [sid for sid, spec in self.specifications.items() if spec["product_id"] == product_id]
        for sid in to_remove:
            del self.specifications[sid]
        return True

    def list_brands(self, *, category_id: Optional[str] = None, include_inactive: bool = False) -> List[str]:
        unique = {
            p["brand"].strip()
            for p in self.products.values()
            if (include_inactive or p["is_active"])
            and (not category_id or p["category_id"] == category_id)
            and p.get("brand")
        }
        return sorted(unique, key=str.lower)

    def list_spec_facets(
        self,
        *,
        category_id: Optional[str] = None,
        include_inactive: bool = False,
    ) -> Dict[str, List[str]]:
        product_ids = {
            pid
            for pid, p in self.products.items()
            if (include_inactive or p["is_active"])
            and (not category_id or p["category_id"] == category_id)
        }
        facets: Dict[str, set[str]] = defaultdict(set)
        for spec in self.specifications.values():
            if spec["product_id"] in product_ids:
                facets[spec["spec_key"]].add(spec["spec_value"])
        return {key: sorted(values, key=str.lower) for key, values in sorted(facets.items())}

    # ------------------------------------------------------------------
    # Specifications
    # ------------------------------------------------------------------
    def list_specifications(self, product_id: str) -> List[Dict[str, Any]]:
        rows = [dict(s) for s in self.specifications.values() if s["product_id"] == product_id]
        rows.sort(key=lambda s: (s["spec_group"].lower(), s["display_order"], s["spec_key"].lower()))
        return rows

    def get_specification_by_id(
        self,
        spec_id: str,
        *,
        product_id: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        spec = self.specifications.get(spec_id)
        if not spec:
            return None
        if product_id and spec["product_id"] != product_id:
            return None
        return dict(spec)

    def create_specification(self, product_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        for spec in self.specifications.values():
            if (
                spec["product_id"] == product_id
                and spec["spec_group"] == payload["spec_group"]
                and spec["spec_key"] == payload["spec_key"]
            ):
                raise ConflictError(
                    f"Specification '{payload['spec_group']} / {payload['spec_key']}' already exists for this product."
                )
        now = _now_iso()
        sid = str(uuid4())
        row = {
            "id": sid,
            "product_id": product_id,
            "spec_group": payload["spec_group"],
            "spec_key": payload["spec_key"],
            "spec_value": payload["spec_value"],
            "unit": payload.get("unit"),
            "display_order": payload.get("display_order", 0),
            "created_at": now,
            "updated_at": now,
        }
        self.specifications[sid] = row
        return dict(row)

    def bulk_upsert_specifications(
        self,
        product_id: str,
        payloads: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for item in payloads:
            existing = next(
                (
                    s
                    for s in self.specifications.values()
                    if s["product_id"] == product_id
                    and s["spec_group"] == item["spec_group"]
                    and s["spec_key"] == item["spec_key"]
                ),
                None,
            )
            if existing:
                existing.update(item)
                existing["updated_at"] = _now_iso()
                results.append(dict(existing))
            else:
                results.append(self.create_specification(product_id, item))
        return results

    def update_specification(
        self,
        product_id: str,
        spec_id: str,
        payload: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        spec = self.specifications.get(spec_id)
        if not spec or spec["product_id"] != product_id:
            return None
        new_group = payload.get("spec_group", spec["spec_group"])
        new_key = payload.get("spec_key", spec["spec_key"])
        for other_id, other in self.specifications.items():
            if (
                other_id != spec_id
                and other["product_id"] == product_id
                and other["spec_group"] == new_group
                and other["spec_key"] == new_key
            ):
                raise ConflictError(
                    f"Specification '{new_group} / {new_key}' already exists for this product."
                )
        spec.update(payload)
        spec["updated_at"] = _now_iso()
        return dict(spec)

    def delete_specification(self, product_id: str, spec_id: str) -> bool:
        spec = self.specifications.get(spec_id)
        if not spec or spec["product_id"] != product_id:
            return False
        del self.specifications[spec_id]
        return True
