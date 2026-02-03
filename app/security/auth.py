"""Basic API key-based auth with read vs write role."""

from fastapi import Header, HTTPException, status

from app.config import settings


def require_api_key(x_api_key: str | None = Header(None, alias="X-API-Key")) -> str:
    """Require a valid API key (read or write). Returns the key for role checks."""
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Key header",
        )
    if x_api_key not in (settings.api_key_read, settings.api_key_write):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key",
        )
    return x_api_key


def require_write_permission(
    x_api_key: str | None = Header(None, alias="X-API-Key"),
) -> str:
    """Require write-capable API key (POST, PUT)."""
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Key header",
        )
    if x_api_key != settings.api_key_write:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Write permission required",
        )
    return x_api_key
