import re
from urllib.parse import urlparse


_SLUG_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def normalize_slug(value: str) -> str:
    """Normalize a slug to lowercase alphanumeric words separated by hyphens."""
    cleaned = _SLUG_NON_ALNUM_RE.sub("-", value.strip().lower()).strip("-")
    if not cleaned:
        raise ValueError("Slug must contain at least one letter or digit.")
    return cleaned


def validate_http_url(value: str | None) -> str | None:
    """Ensure an optional URL is a valid http(s) URL without altering its string value."""
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        raise ValueError("URL must not be empty.")
    parsed = urlparse(stripped)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("URL must be a valid http:// or https:// URL.")
    return stripped
