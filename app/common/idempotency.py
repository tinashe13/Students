"""Idempotency middleware and utilities"""

from typing import Callable

from fastapi import Header, HTTPException, Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware


class IdempotencyMiddleware(BaseHTTPMiddleware):
    """Middleware to handle idempotent requests"""
    
    # HTTP methods that should be idempotent
    IDEMPOTENT_METHODS = {"POST", "PATCH", "PUT"}
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Check idempotency key and cache response if needed"""
        
        # Only process idempotent methods
        if request.method not in self.IDEMPOTENT_METHODS:
            return await call_next(request)
        
        # Get idempotency key from header
        idempotency_key = request.headers.get("Idempotency-Key")
        
        if not idempotency_key:
            # Idempotency key not provided, just process normally
            return await call_next(request)
        
        # TODO: Check if request with this key was already processed
        # - Use Redis to store: idempotency:{key} -> {status, headers, body}
        # - If found, return cached response
        # - If not found, process request and cache response with TTL
        
        response = await call_next(request)
        return response


async def require_idempotency_key(
    idempotency_key: str | None = Header(None, alias="Idempotency-Key"),
) -> str:
    """Dependency to require idempotency key in request"""
    if not idempotency_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Idempotency-Key header is required",
        )
    return idempotency_key

