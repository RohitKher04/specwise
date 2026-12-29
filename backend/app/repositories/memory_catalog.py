from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from app.core.exceptions import ConflictError


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class InMemoryCatalogRepository:
    """In-memory catalog repository for local mock mode (USE_MOCK_DB=true) and tests."""

    def __init__(self, *, seed: bool = True):
        self.categories: Dict[str, Dict[str, Any]] = {}
        self.products: Dict[str, Dict[str, Any]] = {}
        if seed:
            self._seed_defaults()

    def _seed_defaults(self) -> None:
        now = _now_iso()
        cats = [
            ("11111111-1111-1111-1111-111111111101", "Smartphones", "smartphones", "Flagship and value smartphones."),
            ("11111111-1111-1111-1111-111111111102", "Laptops", "laptops", "Ultrabooks and creator laptops."),
            ("11111111-1111-1111-1111-111111111104", "Tablets", "tablets", "Tablets for productivity, sketching, and media."),
        ]
        for cid, name, slug, desc in cats:
            self.categories[cid] = {
                "id": cid,
                "name": name,
                "slug": slug,
                "description": desc,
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
                "Titanium smartphone with A18 Pro chip and 6.3-inch OLED display.",
                "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=800",
                "2026-12-01T10:00:00+00:00",
            ),
            (
                "22222222-2222-2222-2222-222222222202",
                "11111111-1111-1111-1111-111111111101",
                "Samsung Galaxy S24 Ultra",
                "samsung-galaxy-s24-ultra",
                "Samsung",
                "Flagship Android phone with built-in S Pen and 200MP camera.",
                "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800",
                "2026-12-02T10:00:00+00:00",
            ),
            (
                "22222222-2222-2222-2222-222222222204",
                "11111111-1111-1111-1111-111111111102",
                "Apple MacBook Air 13-inch M3",
                "apple-macbook-air-13-m3",
                "Apple",
                "Fanless ultraportable laptop with Apple M3 chip.",
                "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800",
                "2026-12-03T10:00:00+00:00",
            ),
            (
                "22222222-2222-2222-2222-222222222207",
                "11111111-1111-1111-1111-111111111104",
                "Apple iPad Air 11-inch M2",
                "apple-ipad-air-11-m2",
                "Apple",
                "Versatile tablet with Apple M2 chip and Liquid Retina display.",
                "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=800",
                "2026-12-04T10:00:00+00:00",
            ),
        ]
        for pid, cid, name, slug, brand, desc, image_url, created in prods:
            self.products[pid] = {
                "id": pid,
                "category_id": cid,
                "name": name,
                "slug": slug,
                "brand": brand,
                "description": desc,
                "image_url": image_url,
                "is_active": True,
                "created_at": created,
                "updated_at": created,
            }

    def _hydrate_product(self, row: Dict[str, Any]) -> Dict[str, Any]:
        cat = self.categories[row["category_id"]]
        return {
            **row,
            "category": {
                "id": cat["id"],
                "name": cat["name"],
                "slug": cat["slug"],
                "is_active": cat["is_active"],
            },
        }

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
        items = [
            dict(c)
            for c in self.categories.values()
            if include_inactive or c["is_active"]
        ]
        items.sort(key=lambda c: (c["name"].lower(), c["id"]))
        total = len(items)
        start = (page - 1) * limit
        return items[start : start + limit], total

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
        if any(c["name"].lower() == payload["name"].lower() for c in self.categories.values()):
            raise ConflictError(f"Category name '{payload['name']}' already exists.")
        now = _now_iso()
        record = {
            "id": str(uuid4()),
            "name": payload["name"],
            "slug": payload["slug"],
            "description": payload.get("description"),
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        self.categories[record["id"]] = record
        return dict(record)

    def update_category(self, category_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        existing = self.categories.get(category_id)
        if not existing:
            return None
        if "slug" in payload and any(
            c["slug"] == payload["slug"] and c["id"] != category_id
            for c in self.categories.values()
        ):
            raise ConflictError(f"Category slug '{payload['slug']}' already exists.")
        if "name" in payload and any(
            c["name"].lower() == payload["name"].lower() and c["id"] != category_id
            for c in self.categories.values()
        ):
            raise ConflictError(f"Category name '{payload['name']}' already exists.")
        existing.update(payload)
        existing["updated_at"] = _now_iso()
        return dict(existing)

    def has_active_products(self, category_id: str) -> bool:
        return any(
            p["category_id"] == category_id and p["is_active"]
            for p in self.products.values()
        )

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
        rows: List[Dict[str, Any]] = []
        for p in self.products.values():
            cat = self.categories.get(p["category_id"])
            if not cat:
                continue
            if not include_inactive and (not p["is_active"] or not cat["is_active"]):
                continue
            rows.append(
                {
                    "id": p["id"],
                    "name": p["name"],
                    "slug": p["slug"],
                    "brand": p["brand"],
                    "category_id": p["category_id"],
                    "image_url": p["image_url"],
                }
            )
        rows.sort(key=lambda p: (p["name"].lower(), p["id"]))
        total = len(rows)
        start = (page - 1) * limit
        return rows[start : start + limit], total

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
        record = {
            "id": str(uuid4()),
            "category_id": str(payload["category_id"]),
            "name": payload["name"],
            "slug": payload["slug"],
            "brand": payload["brand"],
            "description": payload["description"],
            "image_url": payload.get("image_url"),
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        self.products[record["id"]] = record
        return self._hydrate_product(record)

    def update_product(self, product_id: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        existing = self.products.get(product_id)
        if not existing:
            return None
        if "slug" in payload and any(
            p["slug"] == payload["slug"] and p["id"] != product_id
            for p in self.products.values()
        ):
            raise ConflictError(f"Product slug '{payload['slug']}' already exists.")
        existing.update(payload)
        existing["updated_at"] = _now_iso()
        return self._hydrate_product(existing)
