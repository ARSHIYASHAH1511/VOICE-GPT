from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
from app.services import ContextService, context_service
from app.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)

def get_api_key(api_key: str = Security(api_key_header)) -> str:
    """Validate the API Key provided in headers."""
    if api_key == settings.API_KEY:
        return api_key
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Could not validate API Key credentials",
    )

def get_context_service() -> ContextService:
    """
    Dependency injection for the context service.
    This provides the singleton instance.
    """
    return context_service
