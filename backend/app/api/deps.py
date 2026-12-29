from functools import lru_cache

from fastapi import Depends

from app.core.config import get_settings
from app.db.supabase_client import get_supabase_client
from app.repositories.interfaces import CatalogRepository
from app.repositories.memory_catalog import InMemoryCatalogRepository
from app.repositories.supabase_catalog import SupabaseCatalogRepository
from app.services.category_service import CategoryService
from app.services.product_service import ProductService
from app.services.specification_service import SpecificationService


@lru_cache(maxsize=1)
def _get_mock_repository() -> InMemoryCatalogRepository:
    return InMemoryCatalogRepository(seed=True)


def get_catalog_repository() -> CatalogRepository:
    settings = get_settings()
    if settings.use_mock_db:
        return _get_mock_repository()
    return SupabaseCatalogRepository(get_supabase_client())


def get_category_service(
    repo: CatalogRepository = Depends(get_catalog_repository),
) -> CategoryService:
    return CategoryService(repo)


def get_product_service(
    repo: CatalogRepository = Depends(get_catalog_repository),
) -> ProductService:
    return ProductService(repo)


def get_specification_service(
    repo: CatalogRepository = Depends(get_catalog_repository),
) -> SpecificationService:
    return SpecificationService(repo)
