import re
from uuid import UUID


_SLUG_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def slugify(value: str) -> str:
    """Convert a display name into a URL-safe lowercase hyphenated slug."""
    cleaned = _SLUG_NON_ALNUM_RE.sub("-", value.strip().lower()).strip("-")
    return cleaned or "item"


def is_valid_uuid(value: str) -> bool:
    """Return True if the string parses cleanly as a UUID."""
    try:
        UUID(str(value))
        return True
    except (ValueError, TypeError, AttributeError):
        return False


def ensure_unique_slug(base_slug: str, existing_slugs: set[str]) -> str:
    """Return base_slug if unused, otherwise append -2, -3, etc."""
    if base_slug not in existing_slugs:
        return base_slug
    counter = 2
    while f"{base_slug}-{counter}" in existing_slugs:
        counter += 1
    return f"{base_slug}-{counter}"
